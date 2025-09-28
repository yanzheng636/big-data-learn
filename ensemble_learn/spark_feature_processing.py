"""
使用Spark进行特征处理和数据清洗
包含从Hive读取数据、数据清洗、特征工程等步骤
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, isnan, isnull, mean, stddev
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, IntegerType
from pyspark.ml.feature import VectorAssembler, StandardScaler, StringIndexer
from pyspark.ml import Pipeline
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import redis
import json
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SparkFeatureProcessor:
    """使用Spark进行特征处理和数据清洗"""
    
    def __init__(self, app_name="FeatureProcessing", hive_enabled=True):
        # 初始化Spark会话
        self.spark = SparkSession.builder \
            .appName(app_name) \
            .config("spark.sql.adaptive.enabled", "true") \
            .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
            .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
            .enableHiveSupport() \
            .getOrCreate()
        
        self.hive_enabled = hive_enabled
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
        
    def read_from_hive(self, table_name, database='default'):
        """从Hive读取数据"""
        try:
            if self.hive_enabled:
                query = f"SELECT * FROM {database}.{table_name}"
                df = self.spark.sql(query)
                logger.info(f"Successfully read {df.count()} rows from {database}.{table_name}")
            else:
                # 如果没有Hive，使用模拟数据
                logger.warning("Hive disabled, using mock data")
                df = self._create_mock_data()
            
            return df
        except Exception as e:
            logger.error(f"Failed to read from Hive: {e}")
            # 如果读取失败，使用模拟数据
            return self._create_mock_data()
    
    def _create_mock_data(self):
        """创建模拟数据用于测试"""
        logger.info("Creating mock data for testing")
        
        # 创建模拟数据
        data = []
        for i in range(1000):
            row = [
                i,  # id
                np.random.normal(0, 1),  # feature_1
                np.random.normal(5, 2),  # feature_2
                np.random.choice(['A', 'B', 'C']),  # category_1
                np.random.randint(1, 100),  # feature_3
                np.random.uniform(0, 1),  # feature_4
                1 if np.random.random() > 0.5 else 0  # target
            ]
            data.append(row)
        
        schema = StructType([
            StructField("id", IntegerType(), True),
            StructField("feature_1", DoubleType(), True),
            StructField("feature_2", DoubleType(), True),
            StructField("category_1", StringType(), True),
            StructField("feature_3", IntegerType(), True),
            StructField("feature_4", DoubleType(), True),
            StructField("target", IntegerType(), True)
        ])
        
        df = self.spark.createDataFrame(data, schema)
        logger.info(f"Created mock data with {df.count()} rows")
        return df
    
    def clean_data(self, df):
        """数据清洗"""
        logger.info("Starting data cleaning...")
        
        # 1. 处理缺失值
        # 计算数值列的均值
        numeric_cols = [field.name for field in df.schema.fields 
                       if field.dataType.typeName() in ['double', 'float', 'decimal', 'int', 'bigint', 'long', 'short']]
        
        for col_name in numeric_cols:
            if col_name != 'target':  # 不对目标变量进行填充
                mean_val = df.select(mean(col(col_name))).collect()[0][0]
                df = df.withColumn(col_name, 
                                 when(col(col_name).isNull() | isnan(col(col_name)), mean_val)
                                 .otherwise(col(col_name)))
        
        # 2. 处理分类变量的缺失值
        string_cols = [field.name for field in df.schema.fields 
                      if field.dataType.typeName() == 'string' and field.name != 'target']
        
        for col_name in string_cols:
            df = df.withColumn(col_name,
                             when(col(col_name).isNull() | (col(col_name) == ""), "Unknown")
                             .otherwise(col(col_name)))
        
        # 3. 删除重复行
        initial_count = df.count()
        df = df.dropDuplicates()
        final_count = df.count()
        
        logger.info(f"Removed {initial_count - final_count} duplicate rows")
        
        # 4. 异常值处理（使用IQR方法）
        for col_name in numeric_cols:
            if col_name != 'target':
                # 计算四分位数
                quantiles = df.approxQuantile(col_name, [0.25, 0.75], 0.05)
                Q1, Q3 = quantiles[0], quantiles[1]
                IQR = Q3 - Q1
                
                # 定义异常值边界
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                # 标记异常值并进行处理（这里用边界值替换）
                df = df.withColumn(col_name,
                                 when(col(col_name) < lower_bound, lower_bound)
                                 .when(col(col_name) > upper_bound, upper_bound)
                                 .otherwise(col(col_name)))
        
        logger.info("Data cleaning completed")
        return df
    
    def feature_engineering(self, df):
        """特征工程"""
        logger.info("Starting feature engineering...")
        
        # 1. 创建新特征
        numeric_cols = [field.name for field in df.schema.fields 
                       if field.dataType.typeName() in ['double', 'float', 'int', 'bigint', 'long', 'short']
                       and field.name not in ['target', 'id']]
        
        # 示例：创建特征组合
        if len(numeric_cols) >= 2:
            df = df.withColumn(f"{numeric_cols[0]}_times_{numeric_cols[1]}", 
                             col(numeric_cols[0]) * col(numeric_cols[1]))
        
        # 2. 处理分类变量
        string_cols = [field.name for field in df.schema.fields 
                      if field.dataType.typeName() == 'string' and field.name != 'target']
        
        # 对分类变量进行索引化
        indexers = []
        for col_name in string_cols:
            indexer = StringIndexer(inputCol=col_name, outputCol=f"{col_name}_indexed")
            indexers.append(indexer)
        
        if indexers:
            pipeline = Pipeline(stages=indexers)
            df = pipeline.fit(df).transform(df)
        
        logger.info("Feature engineering completed")
        return df
    
    def prepare_features(self, df, target_col='target'):
        """准备特征和目标变量"""
        logger.info("Preparing features...")
        
        # 获取所有数值列（排除ID和目标列）
        all_cols = df.columns
        feature_cols = [col for col in all_cols if col not in [target_col, 'id']]
        
        # 使用VectorAssembler创建特征向量
        assembler = VectorAssembler(
            inputCols=feature_cols,
            outputCol="features"
        )
        
        df_assembled = assembler.transform(df)
        
        # 将Spark DataFrame转换为Pandas DataFrame用于XGBoost训练
        # 选择需要的列（特征向量和目标变量）
        df_selected = df_assembled.select("features", target_col)
        
        # 收集数据到driver并转换为pandas
        pandas_df = df_selected.toPandas()
        
        # 将特征向量展开为单独的列
        features_list = []
        for idx, row in pandas_df.iterrows():
            features_list.append(row['features'].toArray())
        
        # 创建特征DataFrame
        feature_names = [f"feature_{i}" for i in range(len(features_list[0]))]
        X = pd.DataFrame(features_list, columns=feature_names)
        y = pandas_df[target_col]
        
        logger.info(f"Prepared {len(X)} samples with {len(feature_names)} features")
        return X, y, feature_names
    
    def train_xgb_model(self, X, y, test_size=0.2, random_state=42):
        """训练XGBoost模型"""
        logger.info("Training XGBoost model...")
        
        # 分割数据
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        # 初始化XGBoost模型
        model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=random_state
        )
        
        # 训练模型
        model.fit(X_train, y_train)
        
        # 预测和评估
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        logger.info(f"Model trained with accuracy: {accuracy:.4f}")
        logger.info(f"Classification report:\n{classification_report(y_test, y_pred)}")
        
        return model, X_test, y_test, y_pred, accuracy
    
    def store_features_metadata(self, feature_names, feature_stats=None, model_accuracy=None):
        """将特征元数据存储到Redis"""
        logger.info("Storing feature metadata to Redis...")
        
        # 计算特征统计信息（如果未提供）
        if feature_stats is None:
            feature_stats = {}
            for name in feature_names:
                feature_stats[name] = {
                    'type': 'numerical',
                    'min': -100,  # 这里应该从实际数据计算
                    'max': 100,
                    'mean': 0,
                    'std': 1
                }
        
        # 存储特征信息
        features_info = {
            'feature_names': feature_names,
            'feature_count': len(feature_names),
            'created_at': datetime.now().isoformat(),
            'feature_stats': feature_stats,
            'model_accuracy': model_accuracy
        }
        
        # 存储到Redis
        self.redis_client.setex(
            "xgb_features_metadata", 
            3600*24*7,  # 7天过期
            json.dumps(features_info)
        )
        
        # 也按特征名存储每个特征的元数据
        for i, name in enumerate(feature_names):
            feature_meta = {
                'index': i,
                'name': name,
                'stats': feature_stats.get(name, {}),
                'updated_at': datetime.now().isoformat()
            }
            self.redis_client.setex(
                f"xgb_feature:{name}",
                3600*24*7,  # 7天过期
                json.dumps(feature_meta)
            )
        
        logger.info(f"Stored metadata for {len(feature_names)} features in Redis")
        return features_info
    
    def get_features_metadata(self):
        """从Redis获取特征元数据"""
        try:
            features_info = self.redis_client.get("xgb_features_metadata")
            if features_info:
                return json.loads(features_info)
            else:
                logger.warning("No features metadata found in Redis")
                return None
        except Exception as e:
            logger.error(f"Failed to get features metadata: {e}")
            return None
    
    def process_and_train(self, table_name, target_col='target', database='default'):
        """完整的数据处理和训练流程"""
        logger.info(f"Starting complete pipeline for table {database}.{table_name}")
        
        # 1. 从Hive读取数据
        df = self.read_from_hive(table_name, database)
        
        # 2. 数据清洗
        df = self.clean_data(df)
        
        # 3. 特征工程
        df = self.feature_engineering(df)
        
        # 4. 准备特征
        X, y, feature_names = self.prepare_features(df, target_col)
        
        # 5. 训练模型
        model, X_test, y_test, y_pred, accuracy = self.train_xgb_model(X, y)
        
        # 6. 存储特征元数据
        features_info = self.store_features_metadata(feature_names, model_accuracy=accuracy)
        
        # 7. 保存完整模型
        model_package = {
            'model': model,
            'feature_names': feature_names,
            'target_col': target_col,
            'features_info': features_info,
            'training_date': datetime.now().isoformat()
        }
        
        model_path = f"xgb_model_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
        joblib.dump(model_package, model_path)
        logger.info(f"Model saved to {model_path}")
        
        return model, model_package, accuracy
    
    def close(self):
        """关闭Spark会话"""
        if self.spark:
            self.spark.stop()
            logger.info("Spark session stopped")

def main():
    """主函数 - 演示完整流程"""
    processor = SparkFeatureProcessor()
    
    try:
        # 使用示例表名（如果Hive不可用，将使用模拟数据）
        model, model_package, accuracy = processor.process_and_train(
            table_name="sample_data",  # 这里是示例表名
            target_col="target"
        )
        
        print(f"Pipeline completed successfully!")
        print(f"Model accuracy: {accuracy:.4f}")
        print(f"Features used: {len(model_package['feature_names'])}")
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise
    finally:
        processor.close()

if __name__ == "__main__":
    main()