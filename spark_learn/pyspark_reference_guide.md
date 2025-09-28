# PySpark 参考指南：模式、最佳实践和常用配方

## 目录
1. [PySpark 基础模式](#pyspark-基础模式)
2. [数据处理最佳实践](#数据处理最佳实践)
3. [性能优化技巧](#性能优化技巧)
4. [常见操作配方](#常见操作配方)
5. [机器学习流水线模式](#机器学习流水线模式)
6. [错误处理和调试](#错误处理和调试)
7. [生产环境考虑](#生产环境考虑)

## PySpark 基础模式

### 1. DataFrame 创建和基本操作模式

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

# 推荐的 SparkSession 创建模式
def create_spark_session(app_name, config_dict=None):
    """创建优化的 SparkSession"""
    builder = SparkSession.builder.appName(app_name)
    
    if config_dict:
        for key, value in config_dict.items():
            builder = builder.config(key, value)
    
    # 推荐的配置
    builder = builder \
        .config("spark.sql.adaptive.enabled", "true") \
        .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
    
    return builder.getOrCreate()

# DataFrame 创建的最佳实践
def create_optimized_dataframe(spark, data, schema=None, columns=None):
    """创建优化的 DataFrame"""
    if isinstance(data, list) and data:
        if schema:
            # 使用明确的 schema（推荐）
            return spark.createDataFrame(data, schema)
        elif columns:
            # 使用列名
            return spark.createDataFrame(data, columns)
        else:
            # 让 Spark 推断 schema（性能较差）
            return spark.createDataFrame(data)
    return spark.createDataFrame([], StructType())

# 使用示例
spark = create_spark_session("Reference Guide")

# 带 schema 的 DataFrame 创建
schema = StructType([
    StructField("id", IntegerType(), True),
    StructField("name", StringType(), True),
    StructField("value", DoubleType(), True)
])

data = [(1, "Alice", 100.0), (2, "Bob", 200.0)]
df = create_optimized_dataframe(spark, data, schema=schema)
df.show()
```

### 2. Column 操作模式

```python
# 推荐的列操作模式
def column_operations_examples(df):
    """列操作的最佳实践示例"""
    
    # 1. 使用 withColumn 进行列转换
    df = df.withColumn("new_column", col("value") * 1.1)
    
    # 2. 链式操作
    df = df.withColumn("doubled_value", col("value") * 2) \
           .withColumn("value_squared", pow(col("value"), 2)) \
           .withColumn("value_category", 
                      when(col("value") > 150, "High")
                      .when(col("value") > 100, "Medium")
                      .otherwise("Low"))
    
    # 3. 使用 expr 进行复杂表达式
    df = df.withColumn("complex_calc", 
                      expr("CASE WHEN value > 150 THEN value * 1.2 ELSE value * 0.8 END"))
    
    # 4. 安全的列引用（避免列名冲突）
    df = df.select(
        col("id").alias("user_id"),
        col("name").alias("user_name"),
        col("value")
    )
    
    return df

# 条件操作模式
def conditional_operations(df):
    """条件操作的最佳实践"""
    
    # 使用 when/otherwise 进行条件逻辑
    df = df.withColumn("risk_level",
                      when((col("value") > 150) & (col("name").contains("A")), "High Risk")
                      .when(col("value") < 50, "Low Risk")
                      .otherwise("Medium Risk"))
    
    # 复杂嵌套条件
    df = df.withColumn("status",
                      when(col("value") > 200, "Premium")
                      .when((col("value") > 100) & (col("value") <= 200), "Standard")
                      .when((col("value") > 50) & (col("value") <= 100), "Basic")
                      .otherwise("Unknown"))
    
    return df
```

## 数据处理最佳实践

### 1. 数据源读取最佳实践

```python
def read_optimized_data(spark, file_path, file_format="parquet", options=None):
    """优化的数据读取模式"""
    
    reader = spark.read
    
    # 根据文件格式设置优化选项
    if file_format.lower() == "parquet":
        reader = reader.option("mergeSchema", "true")  # 自动合并 schema 变更
    elif file_format.lower() == "csv":
        reader = reader.option("header", "true") \
                    .option("inferSchema", "true") \
                    .option("multiline", "true") \
                    .option("escape", '"')
    elif file_format.lower() == "json":
        reader = reader.option("multiLine", "true") \
                    .option("allowUnquotedControlChars", "true")
    
    # 应用额外选项
    if options:
        for key, value in options.items():
            reader = reader.option(key, value)
    
    return reader.format(file_format).load(file_path)

# 谓词下推（Predicate Pushdown）示例
def predicate_pushdown_example(spark):
    """谓词下推最佳实践"""
    # 好的做法：在读取时应用过滤器
    df = spark.read.parquet("large_dataset/") \
                 .filter(col("date") >= "2023-01-01") \
                 .filter(col("region") == "US")
    
    # 这样过滤条件会被推送到数据源层面，只读取满足条件的数据
    
    return df

# 列裁剪（Column Pruning）示例
def column_pruning_example(spark):
    """列裁剪最佳实践"""
    # 好的做法：只选择需要的列
    df = spark.read.parquet("large_dataset/") \
                 .select("id", "name", "value")  # 只读取需要的列
    
    return df
```

### 2. 数据写入最佳实践

```python
def write_optimized_data(df, output_path, file_format="parquet", mode="overwrite", options=None):
    """优化的数据写入模式"""
    
    writer = df.write.mode(mode)
    
    # 根据格式设置优化选项
    if file_format.lower() == "parquet":
        writer = writer \
            .option("compression", "snappy") \
            .option("parquet.compression", "snappy")
    elif file_format.lower() == "csv":
        writer = writer.option("header", "true")
    elif file_format.lower() == "json":
        pass  # JSON 默认设置
    
    # 应用额外选项
    if options:
        for key, value in options.items():
            writer = writer.option(key, value)
    
    # 根据数据大小选择合适的分区策略
    if df.rdd.getNumPartitions() > 100:
        print("检测到过多分区，考虑合并")
        df = df.coalesce(20)  # 减少分区数
    
    return writer.format(file_format).save(output_path)

# 分区写入模式
def write_partitioned_data(df, output_path, partition_cols):
    """分区数据写入模式"""
    return df.write \
              .mode("overwrite") \
              .partitionBy(*partition_cols) \
              .parquet(output_path)

# 小文件合并写入
def write_without_small_files(df, output_path, target_partitions=None):
    """避免小文件的写入模式"""
    if target_partitions:
        df = df.coalesce(target_partitions)
    
    return df.write.mode("overwrite").parquet(output_path)
```

## 性能优化技巧

### 1. 分区优化

```python
# 分区策略选择
def optimize_partitions(df, operation_type="join", target_partitions=None):
    """根据操作类型优化分区"""
    
    current_partitions = df.rdd.getNumPartitions()
    
    if operation_type == "join":
        # Join 操作：根据连接键重新分区
        if target_partitions:
            return df.repartition(target_partitions, "join_key")
        else:
            # 通常使用数据大小的对数作为分区数
            import math
            estimated_partitions = max(1, int(math.log(df.count(), 10)))
            return df.repartition(estimated_partitions, "join_key")
    
    elif operation_type == "aggregate":
        # 聚合操作：根据分组键重新分区
        if target_partitions:
            return df.repartition(target_partitions, "group_key")
    
    elif operation_type == "reduce":
        # Reduce 操作：减少分区数
        if not target_partitions:
            target_partitions = max(1, current_partitions // 4)
        return df.coalesce(target_partitions)
    
    return df

# 数据倾斜处理
def handle_data_skew(df, skew_key, threshold=1000000):
    """处理数据倾斜的模式"""
    # 1. 识别倾斜键
    key_counts = df.groupBy(skew_key).count()
    skewed_keys = key_counts.filter(col("count") > threshold).select(skew_key).collect()
    skewed_key_list = [row[0] for row in skewed_keys]
    
    if not skewed_key_list:
        return df  # 没有倾斜，直接返回
    
    # 2. 分离倾斜和普通数据
    skewed_df = df.filter(col(skew_key).isin(skewed_key_list))
    normal_df = df.filter(~col(skew_key).isin(skewed_key_list))
    
    # 3. 对倾斜部分应用额外处理
    skewed_df = skewed_df.withColumn("salt", (rand() * 100).cast(IntegerType()))
    
    # 4. 合并处理
    combined = skewed_df.union(normal_df)
    
    return combined
```

### 2. 缓存策略

```python
from pyspark.storagelevel import StorageLevel

def smart_caching(df, usage_pattern="frequent"):
    """智能缓存策略"""
    
    if usage_pattern == "frequent":
        # 频繁访问：内存优先
        return df.persist(StorageLevel.MEMORY_AND_DISK_SER)
    elif usage_pattern == "occasional":
        # 偶尔访问：磁盘存储
        return df.persist(StorageLevel.DISK_ONLY)
    elif usage_pattern == "repeated_small":
        # 重复的小数据访问
        return df.persist(StorageLevel.MEMORY_ONLY)
    elif usage_pattern == "huge_once":
        # 巨大数据单次访问
        return df.persist(StorageLevel.MEMORY_AND_DISK_SER_2)  # 双副本
    else:
        return df

# 缓存生命周期管理
class CacheManager:
    def __init__(self):
        self.cached_datasets = {}
    
    def cache_dataset(self, df, key, storage_level=StorageLevel.MEMORY_AND_DISK_SER):
        """缓存数据集"""
        cached_df = df.persist(storage_level)
        self.cached_datasets[key] = cached_df
        return cached_df
    
    def get_cached(self, key):
        """获取缓存的数据集"""
        return self.cached_datasets.get(key)
    
    def cleanup(self):
        """清理所有缓存"""
        for key, df in self.cached_datasets.items():
            df.unpersist()
        self.cached_datasets.clear()

# 使用示例
cache_manager = CacheManager()
```

### 3. 广播变量优化

```python
def optimized_broadcast_join(large_df, small_df, join_key):
    """优化的广播连接模式"""
    
    # 检查小表大小（通常小于10MB）
    small_count = small_df.count()
    if small_count < 10000:  # 粗略估计
        # 使用广播连接
        from pyspark.sql.functions import broadcast
        return large_df.join(broadcast(small_df), join_key)
    else:
        # 不使用广播
        return large_df.join(small_df, join_key)

# 广播变量的使用
def use_broadcast_variable(spark, small_data_dict):
    """使用广播变量"""
    broadcast_var = spark.sparkContext.broadcast(small_data_dict)
    
    def lookup_function(key):
        return broadcast_var.value.get(key, "Unknown")
    
    from pyspark.sql.functions import udf
    from pyspark.sql.types import StringType
    
    lookup_udf = udf(lookup_function, StringType())
    return lookup_udf

# 大小表连接示例
def complex_broadcast_join_example(spark):
    """复杂广播连接示例"""
    
    # 假设有一个大表和一个小的代码映射表
    large_df = spark.range(1000000).withColumn("category_id", (col("id") % 100).cast("int"))
    
    # 小的映射表
    category_mapping = spark.createDataFrame([
        (0, "Electronics"), (1, "Clothing"), (2, "Books"), (3, "Home")
    ], ["id", "category_name"])
    
    # 使用广播连接
    from pyspark.sql.functions import broadcast
    result = large_df.join(broadcast(category_mapping), 
                          large_df.category_id == category_mapping.id, 
                          "left")
    
    return result
```

## 常见操作配方

### 1. 数据清洗配方

```python
def clean_data_comprehensive(df):
    """全面数据清洗配方"""
    
    # 1. 处理重复数据
    df = df.dropDuplicates()
    
    # 2. 处理缺失值
    # 数值列：用中位数填充
    numeric_cols = [field.name for field in df.schema.fields 
                   if isinstance(field.dataType, (IntegerType, LongType, FloatType, DoubleType))]
    
    for col_name in numeric_cols:
        # 计算中位数
        median_val = df.approxQuantile(col_name, [0.5], 0.25)[0]
        df = df.withColumn(col_name, 
                          when(col(col_name).isNull(), median_val)
                          .otherwise(col(col_name)))
    
    # 字符串列：用众数或默认值填充
    string_cols = [field.name for field in df.schema.fields 
                  if isinstance(field.dataType, StringType)]
    
    for col_name in string_cols:
        # 获取众数（最频繁的值）
        mode_val = df.groupBy(col_name).count().orderBy(desc("count")).first()
        mode_val = mode_val[col_name] if mode_val else "Unknown"
        
        df = df.withColumn(col_name,
                          when(col(col_name).isNull(), mode_val)
                          .otherwise(col(col_name)))
    
    # 3. 异常值处理（使用 IQR 方法）
    for col_name in numeric_cols:
        # 计算四分位数
        quantiles = df.approxQuantile(col_name, [0.25, 0.75], 0.05)
        Q1, Q3 = quantiles[0], quantiles[1]
        IQR = Q3 - Q1
        
        # 定义异常值边界
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        # 用边界值替换异常值
        df = df.withColumn(col_name,
                          when(col(col_name) < lower_bound, lower_bound)
                          .when(col(col_name) > upper_bound, upper_bound)
                          .otherwise(col(col_name)))
    
    return df

# 数据验证配方
def validate_data(df, validation_rules=None):
    """数据验证配方"""
    if validation_rules is None:
        validation_rules = {}
    
    validation_results = {}
    
    for col_name, rules in validation_rules.items():
        if col_name in df.columns:
            total_count = df.count()
            
            # 检查空值
            null_count = df.filter(col(col_name).isNull()).count()
            validation_results[f"{col_name}_null_pct"] = (null_count / total_count) * 100
            
            if "min_value" in rules:
                min_val = df.agg(min(col(col_name))).collect()[0][0]
                validation_results[f"{col_name}_min_check"] = min_val >= rules["min_value"]
            
            if "max_value" in rules:
                max_val = df.agg(max(col(col_name))).collect()[0][0]
                validation_results[f"{col_name}_max_check"] = max_val <= rules["max_value"]
    
    return validation_results
```

### 2. 复杂聚合配方

```python
def advanced_aggregations(df):
    """高级聚合操作配方"""
    
    # 1. 多维度聚合
    multi_agg = df.groupBy("category", "region").agg(
        sum("amount").alias("total_amount"),
        avg("amount").alias("avg_amount"),
        count("*").alias("transaction_count"),
        expr("percentile_approx(amount, 0.5)").alias("median_amount"),
        collect_list("id").alias("transaction_ids")  # 收集关联ID
    )
    
    # 2. 窗口函数聚合
    from pyspark.sql.window import Window
    
    # 按类别计算累计统计
    window_spec = Window.partitionBy("category").orderBy("date")
    df_with_window = df.withColumn("cumulative_amount", 
                                  sum("amount").over(window_spec)) \
                      .withColumn("moving_avg_3", 
                                 avg("amount").over(window_spec.rowsBetween(-2, 0))) \
                      .withColumn("rank_in_category",
                                 rank().over(window_spec))
    
    # 3. 条件聚合
    conditional_agg = df.groupBy("category").agg(
        sum(when(col("status") == "completed", col("amount"))).alias("completed_amount"),
        count(when(col("status") == "pending", col("id"))).alias("pending_count"),
        sum(when(col("amount") > 1000, 1).otherwise(0)).alias("high_value_count")
    )
    
    return multi_agg, df_with_window, conditional_agg

# 比率和百分比计算
def calculate_ratios_and_percentages(df, group_col, value_col):
    """计算比率和百分比"""
    
    # 计算组内百分比
    window_total = Window.partitionBy(group_col)
    df_with_ratios = df.withColumn("group_total", sum(col(value_col)).over(window_total)) \
                       .withColumn("percentage", 
                                  (col(value_col) / col("group_total")) * 100) \
                       .withColumn("ratio_to_mean",
                                  col(value_col) / avg(col(value_col)).over(window_total))
    
    return df_with_ratios
```

### 3. 连接操作配方

```python
def smart_join_patterns(df1, df2, join_keys, join_type="inner", optimize_broadcast=True):
    """智能连接模式"""
    
    if optimize_broadcast:
        # 智能广播优化
        df1_count = df1.count() if df1.count() < 10000 else 10000  # 限制计算
        df2_count = df2.count() if df2.count() < 10000 else 10000
        
        if df1_count < df2_count and df1_count < 10000:  # df1 较小
            from pyspark.sql.functions import broadcast
            result = df2.join(broadcast(df1), join_keys, join_type)
        elif df2_count < 10000:  # df2 较小
            from pyspark.sql.functions import broadcast
            result = df1.join(broadcast(df2), join_keys, join_type)
        else:
            result = df1.join(df2, join_keys, join_type)
    else:
        result = df1.join(df2, join_keys, join_type)
    
    return result

# 拉链表（Slowly Changing Dimension Type 2）模式
def create_scd_type2(df_current, df_history, key_col, date_col):
    """创建缓慢变化维度类型2"""
    
    # 标记当前有效记录
    df_current = df_current.withColumn("is_current", lit(True)) \
                          .withColumn("valid_from", current_date()) \
                          .withColumn("valid_to", lit(None).cast(DateType()))
    
    # 标记历史记录
    df_history = df_history.withColumn("is_current", 
                                      when(col("valid_to").isNull(), True)
                                      .otherwise(False))
    
    # 合并当前和历史数据
    all_data = df_current.union(df_history)
    
    return all_data
```

## 机器学习流水线模式

### 1. 特征工程流水线

```python
from pyspark.ml import Pipeline
from pyspark.ml.feature import *
from pyspark.ml.classification import LogisticRegression

def create_feature_engineering_pipeline(numeric_cols, categorical_cols):
    """创建特征工程流水线"""
    
    stages = []
    
    # 1. 分类变量处理
    for col_name in categorical_cols:
        # 字符串索引
        indexer = StringIndexer(inputCol=col_name, outputCol=f"{col_name}_indexed")
        stages.append(indexer)
        
        # 独热编码
        encoder = OneHotEncoder(inputCol=f"{col_name}_indexed", outputCol=f"{col_name}_vec")
        stages.append(encoder)
    
    # 2. 数值变量处理
    # 缺失值填充
    imputer = Imputer(inputCols=numeric_cols, outputCols=[f"{col}_imputed" for col in numeric_cols])
    stages.append(imputer)
    
    # 标准化
    scaler = StandardScaler(inputCol="features", outputCol="scaled_features")
    stages.append(scaler)
    
    return Pipeline(stages=stages)

# 完整的 ML 流水线
def create_complete_ml_pipeline(feature_cols, label_col):
    """创建完整的机器学习流水线"""
    
    # 特征向量化
    assembler = VectorAssembler(inputCols=feature_cols, outputCol="features")
    
    # 特征标准化
    scaler = StandardScaler(inputCol="features", outputCol="scaled_features")
    
    # 分类器
    classifier = LogisticRegression(featuresCol="scaled_features", labelCol=label_col)
    
    # 完整流水线
    pipeline = Pipeline(stages=[assembler, scaler, classifier])
    
    return pipeline

# 超参数调优流水线
def create_tuning_pipeline(base_pipeline):
    """创建超参数调优流水线"""
    from pyspark.ml.tuning import CrossValidator, ParamGridBuilder
    from pyspark.ml.evaluation import BinaryClassificationEvaluator
    
    # 评估器
    evaluator = BinaryClassificationEvaluator()
    
    # 参数网格（根据具体分类器调整）
    param_grid = ParamGridBuilder() \
        .addGrid(base_pipeline.stages[-1].regParam, [0.01, 0.1, 1.0]) \
        .addGrid(base_pipeline.stages[-1].elasticNetParam, [0.0, 0.5, 1.0]) \
        .build()
    
    # 交叉验证
    cross_validator = CrossValidator(
        estimator=base_pipeline,
        estimatorParamMaps=param_grid,
        evaluator=evaluator,
        numFolds=5
    )
    
    return cross_validator
```

### 2. 模型评估和监控

```python
from pyspark.ml.evaluation import *

def comprehensive_model_evaluation(predictions):
    """综合模型评估"""
    
    results = {}
    
    # 二分类评估
    if "prediction" in predictions.columns and "label" in predictions.columns:
        # AUC
        auc_evaluator = BinaryClassificationEvaluator()
        results["auc"] = auc_evaluator.evaluate(predictions)
        
        # 准确率
        acc_evaluator = MulticlassClassificationEvaluator(metricName="accuracy")
        results["accuracy"] = acc_evaluator.evaluate(predictions)
        
        # 精确率、召回率、F1
        prec_evaluator = MulticlassClassificationEvaluator(metricName="weightedPrecision")
        rec_evaluator = MulticlassClassificationEvaluator(metricName="weightedRecall")
        f1_evaluator = MulticlassClassificationEvaluator(metricName="f1")
        
        results["precision"] = prec_evaluator.evaluate(predictions)
        results["recall"] = rec_evaluator.evaluate(predictions)
        results["f1"] = f1_evaluator.evaluate(predictions)
    
    # 回归评估（如果适用）
    if "prediction" in predictions.columns and "label" in predictions.columns:
        try:
            rmse_evaluator = RegressionEvaluator(metricName="rmse")
            mae_evaluator = RegressionEvaluator(metricName="mae")
            r2_evaluator = RegressionEvaluator(metricName="r2")
            
            results["rmse"] = rmse_evaluator.evaluate(predictions)
            results["mae"] = mae_evaluator.evaluate(predictions)
            results["r2"] = r2_evaluator.evaluate(predictions)
        except:
            pass  # 如果不是回归问题，跳过
    
    return results

# 模型性能监控
def monitor_model_drift(base_df, new_df, feature_cols):
    """监控模型性能漂移"""
    
    # 比较特征分布
    drift_measures = {}
    
    for col in feature_cols:
        if col in base_df.columns and col in new_df.columns:
            # 计算基本统计信息
            base_stats = base_df.select(col).describe().collect()
            new_stats = new_df.select(col).describe().collect()
            
            # 提取均值和标准差
            base_mean = float(base_stats[1]["summary"])
            new_mean = float(new_stats[1]["summary"])
            base_std = float(base_stats[2]["summary"])
            new_std = float(new_stats[2]["summary"])
            
            # 计算漂移度量
            mean_drift = abs(base_mean - new_mean)
            std_drift = abs(base_std - new_std)
            
            drift_measures[col] = {
                "mean_drift": mean_drift,
                "std_drift": std_drift
            }
    
    return drift_measures
```

## 错误处理和调试

### 1. 常见错误和解决方案

```python
def safe_dataframe_operation(func, *args, **kwargs):
    """安全的数据框架操作"""
    try:
        result = func(*args, **kwargs)
        return result
    except Exception as e:
        print(f"操作失败: {str(e)}")
        # 根据错误类型进行不同的处理
        if "AnalysisException" in str(type(e)):
            print("可能的解决方案: 检查列名是否存在")
        elif "java.lang.OutOfMemoryError" in str(e):
            print("可能的解决方案: 增加executor内存或减少分区")
        return None

# 调试信息收集
def debug_dataframe(df, operation_name="Unknown"):
    """收集 DataFrame 调试信息"""
    print(f"\n=== 调试信息: {operation_name} ===")
    print(f"行数: {df.count()}")
    print(f"分区数: {df.rdd.getNumPartitions()}")
    print("模式:")
    df.printSchema()
    print("前5行:")
    df.show(5, truncate=False)
    print("="*50)

# 性能分析装饰器
def profile_spark_operation(func):
    """性能分析装饰器"""
    import time
    
    def wrapper(*args, **kwargs):
        print(f"开始执行: {func.__name__}")
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            end_time = time.time()
            print(f"{func.__name__} 完成，耗时: {end_time - start_time:.2f}s")
            return result
        except Exception as e:
            end_time = time.time()
            print(f"{func.__name__} 失败，耗时: {end_time - start_time:.2f}s, 错误: {str(e)}")
            raise
    
    return wrapper

@profile_spark_operation
def example_operation(df):
    """示例操作函数"""
    return df.filter(col("value") > 100).count()
```

### 2. 数据验证和质量检查

```python
def data_quality_check(df, checks=None):
    """数据质量检查"""
    if checks is None:
        checks = {
            "row_count": True,
            "null_check": True,
            "duplicate_check": True,
            "schema_validation": True
        }
    
    report = {}
    
    if checks.get("row_count"):
        report["row_count"] = df.count()
    
    if checks.get("null_check"):
        null_report = {}
        for col_name in df.columns:
            null_count = df.filter(col(col_name).isNull()).count()
            null_report[col_name] = null_count
        report["null_counts"] = null_report
    
    if checks.get("duplicate_check"):
        original_count = df.count()
        distinct_count = df.distinct().count()
        report["duplicates"] = original_count - distinct_count
    
    if checks.get("schema_validation"):
        report["schema"] = [(field.name, str(field.dataType)) for field in df.schema.fields]
    
    return report

# 一致性检查
def check_data_consistency(df, consistency_rules):
    """检查数据一致性规则"""
    results = {}
    
    for rule_name, condition in consistency_rules.items():
        try:
            invalid_count = df.filter(~condition).count()
            results[rule_name] = {
                "valid": invalid_count == 0,
                "invalid_count": invalid_count
            }
        except Exception as e:
            results[rule_name] = {"error": str(e)}
    
    return results
```

## 生产环境考虑

### 1. 配置管理

```python
def get_production_spark_config(env="dev"):
    """获取生产环境配置"""
    configs = {
        "dev": {
            "spark.sql.adaptive.enabled": "true",
            "spark.sql.adaptive.coalescePartitions.enabled": "true",
            "spark.serializer": "org.apache.spark.serializer.KryoSerializer",
            "spark.sql.execution.arrow.pyspark.enabled": "true",
            "spark.sql.shuffle.partitions": "200"
        },
        "prod": {
            "spark.sql.adaptive.enabled": "true",
            "spark.sql.adaptive.coalescePartitions.enabled": "true",
            "spark.sql.adaptive.skewJoin.enabled": "true",
            "spark.serializer": "org.apache.spark.serializer.KryoSerializer",
            "spark.sql.execution.arrow.pyspark.enabled": "true",
            "spark.sql.shuffle.partitions": "1000",
            "spark.sql.adaptive.advisoryPartitionSizeInBytes": "128MB",
            "spark.sql.adaptive.coalescePartitions.minPartitionNum": "1",
            "spark.sql.adaptive.coalescePartitions.initialPartitionNum": "100"
        }
    }
    
    return configs.get(env, configs["dev"])

# 动态配置应用
def apply_spark_configurations(spark, config_dict):
    """应用 Spark 配置"""
    for key, value in config_dict.items():
        spark.conf.set(key, value)
    return spark
```

### 2. 监控和日志

```python
import logging

def setup_spark_logging():
    """设置 Spark 日志"""
    # 配置 Python 日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    return logger

def log_spark_metrics(spark, df, operation_name):
    """记录 Spark 指标"""
    logger = setup_spark_logging()
    
    metrics = {
        "operation": operation_name,
        "row_count": df.count(),
        "partition_count": df.rdd.getNumPartitions(),
        "approx_size_bytes": df.rdd.map(lambda x: len(str(x))).sum()
    }
    
    logger.info(f"Spark 操作指标: {metrics}")
    return metrics

# 资源使用监控
def monitor_resource_usage(spark):
    """监控资源使用情况"""
    sc = spark.sparkContext
    
    metrics = {
        "executor_count": sc.statusTracker().getActiveExecutorCount(),
        "stage_count": len(sc.statusTracker().getActiveStageIds()),
        "job_count": len(sc.statusTracker().getActiveJobIds()),
        "memory_fraction": sc.getConf().get("spark.memory.fraction"),
        "memory_storage_fraction": sc.getConf().get("spark.memory.storageFraction")
    }
    
    return metrics
```

### 3. 异常处理和恢复

```python
def robust_spark_job(spark, data_path, output_path, processing_func):
    """健壮的 Spark 作业"""
    
    try:
        # 读取数据
        df = spark.read.parquet(data_path)
        
        # 数据验证
        if df.count() == 0:
            raise ValueError("输入数据为空")
        
        # 数据处理
        result = processing_func(df)
        
        # 写入结果
        result.write.mode("overwrite").parquet(output_path)
        
        print(f"作业成功完成: {output_path}")
        return True
        
    except Exception as e:
        print(f"作业失败: {str(e)}")
        
        # 记录错误信息
        error_info = {
            "error_type": type(e).__name__,
            "error_message": str(e),
            "data_path": data_path,
            "output_path": output_path
        }
        
        print(f"错误详情: {error_info}")
        
        # 可以添加告警逻辑
        # alert_on_failure(error_info)
        
        return False

# 重试机制
def retry_spark_operation(func, max_retries=3, delay=1):
    """带重试的 Spark 操作"""
    import time
    
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            print(f"操作失败，第 {attempt + 1} 次重试: {str(e)}")
            time.sleep(delay * (2 ** attempt))  # 指数退避

# 使用示例
def example_processing(df):
    return df.filter(col("value") > 0).agg(sum("value").alias("total"))

# robust_spark_job(spark, "input.parquet", "output.parquet", example_processing)
```

这份参考指南提供了 PySpark 开发中的各种模式、最佳实践和常用配方，可以帮助开发者在实际项目中应用这些知识，提高开发效率和代码质量。