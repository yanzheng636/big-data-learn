# 大数据 + 特征处理 + 集成学习 (企业级架构学习)

## 1. 整体流程
**用户行为收集 → 数据处理 → 数据存储 → 特征处理 → 消息交互 → 模型训练 → 模型服务**

```mermaid
flowchart LR
    A[用户行为收集 App/Web埋点] --> B[Kafka 消息队列]
    B --> C1[Spark/Flink 实时处理]
    B --> C2[Hive/HDFS 离线存储]
    C1 --> D1[Redis 特征库]
    C1 --> D2[ClickHouse/ELK 分析]
    C2 --> E[XGBoost 模型训练]
    D1 --> F[在线预测服务]
    E --> F[在线预测服务]
```

---

## 2. 核心组件与作用

### 🔹 数据收集
- **埋点 SDK**：采集用户点击、浏览、搜索等行为。  

### 🔹 消息交互
- **Kafka**  
  - 高吞吐、分布式消息队列。  
  - 解耦数据生产者（埋点/日志）与消费者（Spark/Flink/Hive）。  
  - 支撑实时计算和离线计算。  

### 🔹 数据存储
- **Hive / HDFS**：离线数仓，用于批处理、历史数据训练。  
- **Redis**：特征存储与缓存，加速在线预测。  
- **ClickHouse**：列式 OLAP 数据库，做大规模实时统计分析。  
- **ELK (Elasticsearch + Logstash + Kibana)**：日志存储、搜索与监控。  

### 🔹 数据处理
- **Flink / Spark**  
  - 实时计算：清洗、聚合、特征生成。  
  - 批处理：构建训练样本、离线分析。  

### 🔹 模型训练与服务
- **XGBoost**  
  - 集成学习（Boosting 树模型），适合分类/回归。  
  - 在离线数据（Hive/HDFS）上训练，在实时特征（Redis/Kafka）上做推理。  

---

## 3. 企业级典型架构

### 实时链路
```
用户行为 → Kafka → Flink → Redis → 在线预测服务
```

### 离线链路
```
用户行为 → Kafka → Hive/HDFS → Spark/Flink → XGBoost 训练 → 模型上线
```

### 辅助链路
```
用户行为 → Kafka → ELK（日志监控）
用户行为 → Kafka → ClickHouse（行为分析、大屏统计）
```

---

## 4. 技术组件详解

### ✅ Kafka
- 高吞吐消息总线，解耦生产者和消费者。  
- 支撑实时和离线双通道。  

### ✅ Redis
- 特征存储 / 缓存，用于在线预测快速查询。  
- 典型：存储「用户最近点击次数」「7天内交易额」。  

### ✅ Flink
- 实时流处理框架，支持窗口聚合、状态管理。  
- 常用于特征实时加工、流式 ETL。  

### ✅ Hive
- 基于 HDFS 的离线数据仓库。  
- 适合存放大规模历史日志数据，供模型训练使用。  

### ✅ XGBoost
- 高效的梯度提升树（Boosting）。  
- 适合 CTR 预估、分类、推荐、风控等任务。  

### ✅ ClickHouse
- 列式存储 OLAP 数据库，擅长大规模统计分析。  
- 适用于实时大屏、用户画像分析。  

### ✅ ELK
- Elasticsearch + Logstash + Kibana  
- 定位日志系统：存储、检索、告警、可视化监控。  

---

## 5. 示例：Flink → Kafka → HDFS (Python)
```python
from pyflink.table import EnvironmentSettings, TableEnvironment

env_settings = EnvironmentSettings.new_instance().in_streaming_mode().build()
t_env = TableEnvironment.create(env_settings)

# Kafka Source
t_env.execute_sql("""
CREATE TABLE kafka_source (
  user_id STRING,
  item_id STRING,
  event_type STRING,
  ts BIGINT
) WITH (
  'connector' = 'kafka',
  'topic' = 'user_events',
  'properties.bootstrap.servers' = 'kafka:9092',
  'format' = 'json'
)
""")

# HDFS Sink
t_env.execute_sql("""
CREATE TABLE hdfs_sink (
  user_id STRING,
  item_id STRING,
  event_type STRING,
  event_time TIMESTAMP(3)
) WITH (
  'connector' = 'filesystem',
  'path' = 'hdfs://namenode:8020/flink/output/',
  'format' = 'parquet'
)
""")

# Insert
t_env.execute_sql("""
INSERT INTO hdfs_sink
SELECT
  user_id,
  item_id,
  event_type,
  TO_TIMESTAMP_LTZ(ts, 3)
FROM kafka_source
""")
```

---

## 6. 总结
- **Kafka**：数据管道中枢  
- **Flink/Spark**：实时 & 离线数据处理  
- **Hive/HDFS**：离线存储和训练数据仓库  
- **Redis**：特征存储/在线推理  
- **XGBoost**：模型训练与预测  
- **ClickHouse/ELK**：分析与监控  

这是一个企业级可落地的大数据+机器学习架构。  
