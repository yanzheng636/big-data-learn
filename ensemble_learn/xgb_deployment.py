"""
XGBoost模型部署代码
使用Hive+Redis+XGB+FastAPI进行部署
集成Spark特征处理流程
"""

import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import asyncio
import redis
import pyhive
from pyhive import hive
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime, timedelta
import json
import uvicorn
from contextlib import asynccontextmanager
import sys
import os

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI应用
app = FastAPI(title="XGBoost Model API", version="1.0.0")

# Redis连接
redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

# Hive连接参数（这些应该从配置文件中读取）
HIVE_HOST = 'localhost'
HIVE_PORT = 10000
HIVE_DATABASE = 'default'

class PredictionRequest(BaseModel):
    """预测请求模型"""
    features: List[float] = Field(..., description="特征值列表")
    user_id: str = Field(..., description="用户ID")
    request_id: Optional[str] = Field(None, description="请求ID")

class PredictionResponse(BaseModel):
    """预测响应模型"""
    prediction: float
    probability: Optional[float] = None
    request_id: str
    timestamp: str
    feature_validation: Optional[Dict[str, Any]] = None

class BatchPredictionRequest(BaseModel):
    """批量预测请求模型"""
    data: List[PredictionRequest]
    batch_id: str = Field(..., description="批次ID")

class ModelInfoResponse(BaseModel):
    """模型信息响应"""
    model_version: str
    feature_count: int
    model_accuracy: Optional[float]
    last_trained: str
    feature_metadata: Optional[Dict[str, Any]]

class FeatureMetadataResponse(BaseModel):
    """特征元数据响应"""
    feature_names: List[str]
    feature_count: int
    created_at: str
    feature_stats: Optional[Dict[str, Any]]
    model_accuracy: Optional[float]

class XGBModelDeployer:
    """XGBoost模型部署器"""
    
    def __init__(self, model_path: str = None):
        self.model = None
        self.feature_names = None
        self.label_name = None
        self.model_info = {}
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
        if model_path:
            self.load_model(model_path)
    
    def connect_to_hive(self):
        """连接到Hive数据库"""
        try:
            conn = hive.Connection(
                host=HIVE_HOST,
                port=HIVE_PORT,
                database=HIVE_DATABASE,
                auth='NOSASL'  # 根据实际认证方式调整
            )
            logger.info("Successfully connected to Hive")
            return conn
        except Exception as e:
            logger.error(f"Failed to connect to Hive: {e}")
            raise
    
    def fetch_data_from_hive(self, query: str):
        """从Hive获取数据"""
        conn = self.connect_to_hive()
        try:
            df = pd.read_sql(query, conn)
            logger.info(f"Fetched {len(df)} rows from Hive")
            return df
        except Exception as e:
            logger.error(f"Failed to fetch data from Hive: {e}")
            raise
        finally:
            conn.close()
    
    def load_model(self, filepath: str):
        """加载训练好的模型"""
        try:
            loaded = joblib.load(filepath)
            
            # 检查是否是新的模型格式（包含Spark特征处理信息）
            if isinstance(loaded, dict) and 'model' in loaded:
                self.model = loaded['model']
                self.feature_names = loaded['feature_names']
                self.label_name = loaded.get('target_col', 'target')
                self.model_info = loaded.get('features_info', {})
            else:
                # 兼容旧格式
                self.model = loaded['model']
                self.feature_names = loaded['feature_names']
                self.label_name = loaded['label_name']
                
                # 记录模型信息
                self.model_info = {
                    'version': '1.0.0',
                    'feature_count': len(self.feature_names) if self.feature_names else 0,
                    'last_loaded': datetime.now().isoformat()
                }
            
            logger.info(f"Model loaded from {filepath}")
            logger.info(f"Model features: {self.feature_names}")
            logger.info(f"Feature count: {len(self.feature_names) if self.feature_names else 0}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def validate_features(self, features: List[float]) -> Dict[str, Any]:
        """验证特征输入"""
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }
        
        if not self.feature_names:
            validation_result['is_valid'] = False
            validation_result['errors'].append("Model not loaded or feature names not available")
            return validation_result
        
        expected_count = len(self.feature_names)
        actual_count = len(features)
        
        if actual_count != expected_count:
            validation_result['is_valid'] = False
            validation_result['errors'].append(
                f"Expected {expected_count} features, got {actual_count}"
            )
            return validation_result
        
        # 检查特征值是否在合理范围内（从Redis获取特征统计信息）
        features_info = self.get_features_metadata()
        if features_info and 'feature_stats' in features_info:
            feature_stats = features_info['feature_stats']
            for i, value in enumerate(features):
                feature_name = self.feature_names[i] if i < len(self.feature_names) else f"feature_{i}"
                
                if feature_name in feature_stats:
                    stats = feature_stats[feature_name]
                    min_val = stats.get('min', float('-inf'))
                    max_val = stats.get('max', float('inf'))
                    
                    if value < min_val or value > max_val:
                        validation_result['warnings'].append(
                            f"Feature '{feature_name}' value {value} is out of expected range [{min_val}, {max_val}]"
                        )
        
        return validation_result

    def predict_single(self, features: List[float]) -> Dict[str, Any]:
        """单个预测"""
        if self.model is None:
            raise ValueError("Model not loaded")
        
        # 验证特征
        validation = self.validate_features(features)
        if not validation['is_valid']:
            raise ValueError(f"Feature validation failed: {'; '.join(validation['errors'])}")
        
        # 转换为DataFrame
        X = pd.DataFrame([features], columns=self.feature_names)
        
        # 预测
        prediction = self.model.predict(X)[0]
        
        # 如果模型支持概率预测
        probability = None
        if hasattr(self.model, 'predict_proba'):
            proba = self.model.predict_proba(X)[0]
            probability = float(max(proba))
        
        result = {
            'prediction': float(prediction),
            'probability': probability,
            'feature_validation': validation
        }
        
        return result
    
    def predict_batch(self, features_list: List[List[float]]) -> List[Dict[str, Any]]:
        """批量预测"""
        if self.model is None:
            raise ValueError("Model not loaded")
        
        predictions = []
        for features in features_list:
            pred_result = self.predict_single(features)
            predictions.append(pred_result)
        
        return predictions
    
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
    
    def cache_prediction(self, request_id: str, result: Dict[str, Any]):
        """缓存预测结果到Redis"""
        try:
            cache_key = f"xgb_prediction:{request_id}"
            redis_client.setex(
                cache_key, 
                3600,  # 1小时过期
                json.dumps(result)
            )
            logger.info(f"Cached prediction for request {request_id}")
        except Exception as e:
            logger.error(f"Failed to cache prediction: {e}")
    
    def get_cached_prediction(self, request_id: str) -> Optional[Dict[str, Any]]:
        """从Redis获取缓存的预测结果"""
        try:
            cache_key = f"xgb_prediction:{request_id}"
            cached_result = redis_client.get(cache_key)
            if cached_result:
                logger.info(f"Retrieved cached prediction for request {request_id}")
                return json.loads(cached_result)
            return None
        except Exception as e:
            logger.error(f"Failed to retrieve cached prediction: {e}")
            return None
    
    def cache_prediction(self, request_id: str, result: Dict[str, Any]):
        """缓存预测结果到Redis"""
        try:
            cache_key = f"xgb_prediction:{request_id}"
            redis_client.setex(
                cache_key, 
                3600,  # 1小时过期
                json.dumps(result)
            )
            logger.info(f"Cached prediction for request {request_id}")
        except Exception as e:
            logger.error(f"Failed to cache prediction: {e}")
    
    def get_cached_prediction(self, request_id: str) -> Optional[Dict[str, Any]]:
        """从Redis获取缓存的预测结果"""
        try:
            cache_key = f"xgb_prediction:{request_id}"
            cached_result = redis_client.get(cache_key)
            if cached_result:
                logger.info(f"Retrieved cached prediction for request {request_id}")
                return json.loads(cached_result)
            return None
        except Exception as e:
            logger.error(f"Failed to retrieve cached prediction: {e}")
            return None
    
    def train_from_hive(self, table_name: str, target_column: str):
        """从Hive表中获取数据并训练模型"""
        logger.info(f"Training model from Hive table {table_name}")
        
        # 从Hive获取数据
        query = f"SELECT * FROM {table_name}"
        df = self.fetch_data_from_hive(query)
        
        # 准备数据
        X, y = self.prepare_data(df, target_column)
        
        # 分割数据
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # 训练模型
        self.model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42
        )
        
        self.model.fit(X_train, y_train)
        
        # 评估模型
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        # 更新模型信息
        self.model_info.update({
            'accuracy': accuracy,
            'last_trained': datetime.now().isoformat()
        })
        
        logger.info(f"Model trained with accuracy: {accuracy:.4f}")
        return accuracy

    def prepare_data(self, df: pd.DataFrame, target_column: str):
        """准备训练数据"""
        if target_column not in df.columns:
            raise ValueError(f"Target column '{target_column}' not found in DataFrame")
        
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        self.feature_names = X.columns.tolist()
        
        return X, y

# 初始化模型部署器
model_deployer = XGBModelDeployer()

@app.on_event("startup")
async def startup_event():
    """应用程序启动时的初始化"""
    logger.info("Starting XGBoost Model API...")
    
    # 尝试加载模型（如果存在）
    model_path = "xgb_model.pkl"
    if os.path.exists(model_path):
        try:
            model_deployer.load_model(model_path)
            logger.info("Model loaded on startup")
        except Exception as e:
            logger.error(f"Failed to load model on startup: {e}")
    else:
        logger.warning("No model file found, please train a model first")

@app.get("/")
async def root():
    """根端点"""
    return {"message": "XGBoost Model API", "status": "running"}

@app.get("/model/info", response_model=ModelInfoResponse)
async def get_model_info():
    """获取模型信息"""
    if not model_deployer.model:
        raise HTTPException(status_code=404, detail="Model not loaded")
    
    info = model_deployer.model_info.copy()
    info['model_version'] = info.get('version', 'unknown')
    info['feature_count'] = info.get('feature_count', 0)
    info['model_accuracy'] = info.get('model_accuracy') or info.get('accuracy')
    info['last_trained'] = info.get('last_trained', info.get('training_date', 'unknown'))
    
    # 获取特征元数据
    features_metadata = model_deployer.get_features_metadata()
    info['feature_metadata'] = features_metadata
    
    return ModelInfoResponse(**info)

@app.get("/features/info", response_model=FeatureMetadataResponse)
async def get_features_info():
    """获取特征元数据信息"""
    features_info = model_deployer.get_features_metadata()
    if not features_info:
        raise HTTPException(status_code=404, detail="Features metadata not found")
    
    return FeatureMetadataResponse(
        feature_names=features_info.get('feature_names', []),
        feature_count=features_info.get('feature_count', 0),
        created_at=features_info.get('created_at', ''),
        feature_stats=features_info.get('feature_stats'),
        model_accuracy=features_info.get('model_accuracy')
    )

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """单个预测"""
    request_id = request.request_id or f"req_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{np.random.randint(1000, 9999)}"
    
    # 检查缓存
    cached_result = model_deployer.get_cached_prediction(request_id)
    if cached_result:
        return PredictionResponse(
            prediction=cached_result['prediction'],
            probability=cached_result.get('probability'),
            request_id=request_id,
            timestamp=datetime.now().isoformat(),
            feature_validation=cached_result.get('feature_validation')
        )
    
    try:
        # 执行预测
        result = model_deployer.predict_single(request.features)
        
        # 缓存结果
        model_deployer.cache_prediction(request_id, result)
        
        # 记录请求（可以存储到Redis或数据库）
        redis_client.hset(
            f"xgb_requests:{request.user_id}",
            request_id,
            json.dumps({
                'features': request.features,
                'feature_validation': result.get('feature_validation'),
                'timestamp': datetime.now().isoformat()
            })
        )
        
        return PredictionResponse(
            prediction=result['prediction'],
            probability=result.get('probability'),
            request_id=request_id,
            timestamp=datetime.now().isoformat(),
            feature_validation=result.get('feature_validation')
        )
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.post("/predict/batch", response_model=List[PredictionResponse])
async def predict_batch(request: BatchPredictionRequest):
    """批量预测"""
    results = []
    
    try:
        # 提取所有特征
        all_features = [req.features for req in request.data]
        
        # 批量预测
        batch_results = model_deployer.predict_batch(all_features)
        
        # 构建响应
        for i, (req, pred_result) in enumerate(zip(request.data, batch_results)):
            request_id = req.request_id or f"batch_{request.batch_id}_req_{i}"
            
            result = PredictionResponse(
                prediction=pred_result['prediction'],
                probability=pred_result.get('probability'),
                request_id=request_id,
                timestamp=datetime.now().isoformat(),
                feature_validation=pred_result.get('feature_validation')
            )
            
            results.append(result)
            
            # 缓存每个结果
            model_deployer.cache_prediction(request_id, pred_result)
        
        return results
    except Exception as e:
        logger.error(f"Batch prediction failed: {e}")
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")

@app.post("/train/from_hive")
async def train_from_hive(table_name: str, target_column: str):
    """从Hive表训练模型"""
    try:
        accuracy = model_deployer.train_from_hive(table_name, target_column)
        
        # 保存模型
        model_path = f"xgb_model_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
        joblib.dump({
            'model': model_deployer.model,
            'feature_names': model_deployer.feature_names,
            'label_name': target_column
        }, model_path)
        
        return {
            "message": "Model trained successfully",
            "accuracy": accuracy,
            "model_path": model_path
        }
    except Exception as e:
        logger.error(f"Training failed: {e}")
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "model_loaded": model_deployer.model is not None,
        "redis_connected": redis_client.ping() if redis_client else False
    }

@app.get("/requests/{user_id}")
async def get_user_requests(user_id: str):
    """获取用户请求历史"""
    try:
        requests = redis_client.hgetall(f"xgb_requests:{user_id}")
        return {"user_id": user_id, "requests": requests}
    except Exception as e:
        logger.error(f"Failed to get user requests: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get user requests: {str(e)}")

def run_server():
    """运行FastAPI服务器"""
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

if __name__ == "__main__":
    run_server()