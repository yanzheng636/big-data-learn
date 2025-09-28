# XGBoost模型训练与部署

这个项目包含了使用XGBoost进行模型训练和部署的完整示例，支持从CSV文件进行dummy训练以及使用Spark+Hive+Redis+FastAPI进行正式部署。

## 项目结构

```
ensemble_learn/
├── train_xgb_model.py          # XGBoost模型训练代码（包含dummy训练）
├── spark_feature_processing.py # 使用Spark进行特征处理和数据清洗
├── xgb_deployment.py           # XGBoost模型部署代码（Hive+Redis+XGB+FastAPI）
├── end_to_end_pipeline.py      # 端到端流程演示脚本
├── test_deployment.py          # 部署代码测试脚本
├── requirements.txt            # 项目依赖
├── sample_data.csv             # 示例数据文件
└── README.md                  # 本说明文件
```

## 环境要求

- Python 3.7+
- Redis服务器
- Hive服务器（用于正式部署）
- FastAPI兼容的Web服务器

## 安装依赖

```bash
pip install -r requirements.txt
```

## Dummy训练示例

### 1. 运行dummy训练

```bash
cd ensemble_learn
python train_xgb_model.py
```

这将：
- 创建一个虚拟数据集
- 训练XGBoost模型
- 保存模型到本地文件

## 正式部署

### 1. 启动Redis服务器

```bash
redis-server
```

### 2. 配置Hive连接

在 `xgb_deployment.py` 中修改以下参数：

```python
HIVE_HOST = 'your_hive_host'
HIVE_PORT = your_hive_port
HIVE_DATABASE = 'your_database'
```

### 3. 启动FastAPI服务器

```bash
cd ensemble_learn
python xgb_deployment.py
```

或者使用uvicorn直接运行：

```bash
cd ensemble_learn
uvicorn xgb_deployment:app --host 0.0.0.0 --port 8000
```

## API端点

### 模型信息
- `GET /model/info` - 获取模型信息

### 预测端点
- `POST /predict` - 单个预测
- `POST /predict/batch` - 批量预测

### 训练端点
- `POST /train/from_hive` - 从Hive数据训练模型

### 健康检查
- `GET /health` - 健康检查

### 请求历史
- `GET /requests/{user_id}` - 获取用户请求历史

## 使用示例\n\n### 1. Dummy训练示例\n\n```bash\n# 运行dummy训练\ncd ensemble_learn\npython train_xgb_model.py\n```\n\n### 2. 从CSV文件训练模型\n\n```python\nfrom train_xgb_model import XGBModelTrainer\n\n# 初始化训练器\ntrainer = XGBModelTrainer()\n\n# 加载CSV数据\ndf = trainer.load_dummy_data('sample_data.csv')\n\n# 准备数据\nX, y = trainer.prepare_data(df, target_column='target')\n\n# 训练模型\nX_test, y_test, y_pred = trainer.train_model(X, y)\n\n# 保存模型\ntrainer.save_model('xgb_model.pkl')\n```\n\n### 3. API使用示例\n\n#### 单个预测\n\n```bash\ncurl -X POST \"http://localhost:8000/predict\" \\\n     -H \"Content-Type: application/json\" \\\n     -d '{\n       \"features\": [1.2, 0.5, -0.3, 1.8, 2.1, -0.7, 0.9, -1.2, 0.4, 1.1],\n       \"user_id\": \"user123\",\n       \"request_id\": \"req123\"\n     }'\n```

### 批量预测

```bash
curl -X POST "http://localhost:8000/predict/batch" \
     -H "Content-Type: application/json" \
     -d '{
       "batch_id": "batch123",
       "data": [
         {
           "features": [1.2, 3.4, 5.6, 7.8, 9.0],
           "user_id": "user123"
         },
         {
           "features": [0.1, 0.2, 0.3, 0.4, 0.5],
           "user_id": "user123"
         }
       ]
     }'
```

## 数据流程

### 训练阶段
1. 从Hive数据库获取训练数据
2. 使用XGBoost训练模型
3. 保存模型到本地
4. 模型信息存储到Redis

### 预测阶段
1. 接收预测请求
2. 检查Redis缓存
3. 如果缓存不存在，使用XGBoost模型预测
4. 将结果存储到Redis缓存
5. 返回预测结果

## 系统架构

### 完整架构图
```
                    +------------------+
                    |   Client Apps    |
                    +--------+---------+
                             |
                    +--------v---------+
                    |   FastAPI API    |
                    |   (Load Balancer)|
                    +--------+---------+
                             |
        +--------------------v--------------------+
        |              Redis Layer                |
        |  (Feature Metadata + Prediction Caching)|
        +--------------------+--------------------+
                             |
        +--------------------v--------------------+
        |              XGBoost Model              |
        |    (Core Prediction Logic)              |
        +--------------------+--------------------+
                             |
        +--------------------v--------------------+
        |               Spark Engine              |
        |      (Feature Processing & ETL)         |
        +--------------------+--------------------+
                             |
        +--------------------v--------------------+
        |              Hive Database              |
        |        (Raw Data Storage)               |
        +-----------------------------------------+
```

### 组件说明

1. **API层 (FastAPI)**
   - RESTful API接口
   - 请求验证和处理
   - 负载均衡支持
   - 实时预测服务

2. **缓存层 (Redis)**
   - 预测结果缓存
   - 特征元数据存储
   - 会话数据存储
   - 请求历史记录

3. **模型层 (XGBoost)**
   - 模型训练
   - 实时预测
   - 模型版本管理
   - 特征验证

4. **特征处理层 (Spark)**
   - 数据清洗和预处理
   - 特征工程和转换
   - 大数据ETL操作
   - 特征统计计算

5. **数据层 (Hive)**
   - 原始数据存储
   - 历史数据管理
   - 批量数据处理

## 技术栈

- **XGBoost**: 用于模型训练和预测
- **Hive**: 用于存储和检索大数据集
- **Redis**: 用于缓存预测结果和会话数据
- **FastAPI**: 用于构建REST API
- **Pandas**: 用于数据处理
- **Scikit-learn**: 用于模型评估

## 配置选项

可以在代码中配置以下参数：

- 模型超参数
- Redis连接参数
- Hive连接参数
- API端口和主机

## 错误处理

API包含完整的错误处理机制：

- 输入验证
- 模型加载错误
- 数据库连接错误
- 预测执行错误

## 性能优化

- Redis缓存减少重复计算
- 批量预测提高吞吐量
- 连接池管理数据库连接
- 内存优化的数据处理

## 安全考虑

- 输入数据验证
- 请求限制（需要进一步实现）
- 连接参数安全存储（建议使用环境变量）