"""
测试XGBoost部署代码
验证模型加载和预测功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from xgb_deployment import XGBModelDeployer
import numpy as np

def test_model_loading():
    """测试模型加载功能"""
    print("Testing model loading...")
    
    # 初始化部署器
    deployer = XGBModelDeployer()
    
    # 加载模型
    try:
        deployer.load_model('xgb_model.pkl')
        print("✓ Model loaded successfully")
        print(f"✓ Model features: {deployer.feature_names}")
        print(f"✓ Model info: {deployer.model_info}")
        return True
    except Exception as e:
        print(f"✗ Failed to load model: {e}")
        return False

def test_single_prediction():
    """测试单个预测功能"""
    print("\nTesting single prediction...")
    
    deployer = XGBModelDeployer()
    
    try:
        deployer.load_model('xgb_model.pkl')
        
        # 创建测试数据
        test_features = [1.0] * len(deployer.feature_names)  # 使用与训练时相同数量的特征
        
        # 执行预测
        result = deployer.predict_single(test_features)
        print(f"✓ Prediction result: {result}")
        return True
    except Exception as e:
        print(f"✗ Failed to make prediction: {e}")
        return False

def test_batch_prediction():
    """测试批量预测功能"""
    print("\nTesting batch prediction...")
    
    deployer = XGBModelDeployer()
    
    try:
        deployer.load_model('xgb_model.pkl')
        
        # 创建测试数据
        test_features_list = [
            [1.0] * len(deployer.feature_names),
            [0.5] * len(deployer.feature_names),
            [-0.5] * len(deployer.feature_names)
        ]
        
        # 执行批量预测
        results = deployer.predict_batch(test_features_list)
        print(f"✓ Batch prediction results: {results}")
        return True
    except Exception as e:
        print(f"✗ Failed to make batch prediction: {e}")
        return False

def main():
    """主函数"""
    print("XGBoost Deployment Test")
    print("=" * 30)
    
    success_count = 0
    total_tests = 3
    
    if test_model_loading():
        success_count += 1
    
    if test_single_prediction():
        success_count += 1
    
    if test_batch_prediction():
        success_count += 1
    
    print(f"\nTest Results: {success_count}/{total_tests} tests passed")
    
    if success_count == total_tests:
        print("✓ All tests passed!")
        return True
    else:
        print("✗ Some tests failed!")
        return False

if __name__ == "__main__":
    main()