"""
XGBoost模型训练与部署代码
包含dummy训练和正式部署两个版本
"""

import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
from datetime import datetime
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class XGBModelTrainer:
    """XGBoost模型训练器"""
    
    def __init__(self):
        self.model = None
        self.feature_names = None
        self.label_name = None
    
    def load_dummy_data(self, csv_path):
        """
        加载CSV数据（dummy训练）
        """
        logger.info(f"Loading data from {csv_path}")
        df = pd.read_csv(csv_path)
        logger.info(f"Data shape: {df.shape}")
        logger.info(f"Columns: {df.columns.tolist()}")
        return df
    
    def prepare_data(self, df, target_column):
        """
        数据准备：分离特征和标签
        """
        if target_column not in df.columns:
            raise ValueError(f"Target column '{target_column}' not found in DataFrame")
        
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        self.feature_names = X.columns.tolist()
        self.label_name = target_column
        
        return X, y
    
    def train_model(self, X, y, test_size=0.2, random_state=42):
        """
        训练XGBoost模型
        """
        logger.info("Splitting data into train and test sets...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        logger.info("Initializing XGBoost classifier...")
        self.model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=random_state
        )
        
        logger.info("Training the model...")
        self.model.fit(X_train, y_train)
        
        logger.info("Making predictions...")
        y_pred = self.model.predict(X_test)
        
        # 评估模型
        accuracy = accuracy_score(y_test, y_pred)
        logger.info(f"Model accuracy: {accuracy:.4f}")
        logger.info(f"Classification report:\n{classification_report(y_test, y_pred)}")
        
        return X_test, y_test, y_pred
    
    def save_model(self, filepath):
        """
        保存训练好的模型
        """
        if self.model is None:
            raise ValueError("No model to save. Train a model first.")
        
        joblib.dump({
            'model': self.model,
            'feature_names': self.feature_names,
            'label_name': self.label_name
        }, filepath)
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath):
        """
        加载训练好的模型
        """
        loaded = joblib.load(filepath)
        self.model = loaded['model']
        self.feature_names = loaded['feature_names']
        self.label_name = loaded['label_name']
        logger.info(f"Model loaded from {filepath}")


def create_dummy_dataset():
    """
    创建一个dummy数据集用于训练示例
    """
    np.random.seed(42)
    n_samples = 1000
    n_features = 10
    
    # 创建特征
    X = np.random.randn(n_samples, n_features)
    feature_names = [f'feature_{i}' for i in range(n_features)]
    
    # 创建目标变量（二分类）
    y = (X[:, 0] + X[:, 1] + np.random.randn(n_samples) * 0.5 > 0).astype(int)
    
    # 转换为DataFrame
    df = pd.DataFrame(X, columns=feature_names)
    df['target'] = y
    
    return df


def main():
    """
    主函数 - 演示dummy训练过程
    """
    trainer = XGBModelTrainer()
    
    # 创建dummy数据集
    logger.info("Creating dummy dataset...")
    df = create_dummy_dataset()
    
    # 保存dummy数据集
    dummy_csv_path = 'dummy_dataset.csv'
    df.to_csv(dummy_csv_path, index=False)
    logger.info(f"Dummy dataset saved to {dummy_csv_path}")
    
    # 加载数据
    df = trainer.load_dummy_data(dummy_csv_path)
    
    # 准备数据
    X, y = trainer.prepare_data(df, target_column='target')
    
    # 训练模型
    X_test, y_test, y_pred = trainer.train_model(X, y)
    
    # 保存模型
    model_path = 'xgb_model.pkl'
    trainer.save_model(model_path)
    
    # 清理临时文件
    if os.path.exists(dummy_csv_path):
        os.remove(dummy_csv_path)
        logger.info(f"Temporary file {dummy_csv_path} removed")


if __name__ == "__main__":
    main()