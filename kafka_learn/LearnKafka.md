# Kafka 学习笔记

## 1. Kafka 简介

Apache Kafka 是一个分布式流处理平台，最初由 LinkedIn 开发，后来成为 Apache 软件基金会的开源项目。Kafka 被设计用来处理实时数据流，具有高吞吐量、可扩展性和容错性。

### 主要特性
- **高吞吐量**：能够处理每秒数百万条消息
- **低延迟**：通常在毫秒级别
- **持久性**：消息持久化到磁盘，保证数据不丢失
- **可扩展性**：支持水平扩展，可以添加更多节点
- **容错性**：支持数据复制，防止数据丢失

### 核心概念
- **Producer**：生产者，向 Kafka 集群发送消息
- **Consumer**：消费者，从 Kafka 集群接收消息
- **Broker**：Kafka 服务器，管理消息的存储和传递
- **Topic**：主题，消息分类的逻辑单元
- **Partition**：分区，Topic 的物理分片
- **Offset**：偏移量，消息在分区中的唯一标识
- **Consumer Group**：消费者组，一组消费者的逻辑集合

## 2. Kafka Python 客户端

### 安装 Python Kafka 客户端
```bash
# 安装 kafka-python
pip install kafka-python

# 或安装 confluent-kafka（性能更好）
pip install confluent-kafka
```

### 使用 kafka-python

#### 生产者示例
```python
from kafka import KafkaProducer
import json

# 创建生产者实例
producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

# 发送消息到指定主题
producer.send('test-topic', {'key': 'value', 'timestamp': '2023-05-01'})

# 等待所有消息发送完成
producer.flush()
producer.close()
```

#### 消费者示例
```python
from kafka import KafkaConsumer
import json

# 创建消费者实例
consumer = KafkaConsumer(
    'test-topic',
    bootstrap_servers=['localhost:9092'],
    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
    auto_offset_reset='earliest',  # 从最早的消息开始消费
    enable_auto_commit=True        # 自动提交偏移量
)

# 持续消费消息
for message in consumer:
    print(f"Received message: {message.value} from partition {message.partition}")
```

#### 消费者组示例
```python
from kafka import KafkaConsumer
import json

# 创建消费者实例，指定消费者组
consumer = KafkaConsumer(
    'test-topic',
    bootstrap_servers=['localhost:9092'],
    group_id='my-consumer-group',
    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
    auto_offset_reset='earliest'
)

# 消费消息
for message in consumer:
    print(f"Message: {message.value}")
    # 手动提交偏移量
    consumer.commit()
```

### 使用 confluent-kafka（推荐）

#### 高性能生产者
```python
from confluent_kafka import Producer
import json

def delivery_report(err, msg):
    """消息发送回调函数"""
    if err is not None:
        print(f"Message delivery failed: {err}")
    else:
        print(f"Message delivered to {msg.topic()} [{msg.partition()}]")

# 配置生产者
conf = {
    'bootstrap.servers': 'localhost:9092'
}

producer = Producer(conf)

# 发送消息
data = {'key': 'value', 'timestamp': '2023-05-01'}
producer.produce('test-topic', 
                key='my-key', 
                value=json.dumps(data).encode('utf-8'),
                callback=delivery_report)

# 等待所有消息发送完成
producer.flush()
```

#### 高性能消费者
```python
from confluent_kafka import Consumer, KafkaException
import json

# 配置消费者
conf = {
    'bootstrap.servers': 'localhost:9092',
    'group.id': 'my-consumer-group',
    'auto.offset.reset': 'earliest'
}

consumer = Consumer(conf)

# 订阅主题
consumer.subscribe(['test-topic'])

try:
    while True:
        # 拉取消息
        msg = consumer.poll(timeout=1.0)
        
        if msg is None:
            continue
        if msg.error():
            if msg.error().code() == KafkaException._PARTITION_EOF:
                continue
            else:
                print(msg.error())
                break
        
        # 处理消息
        data = json.loads(msg.value().decode('utf-8'))
        print(f'Received message: {data}')
        
except KeyboardInterrupt:
    pass
finally:
    consumer.close()
```

## 5. Kafka 高级特性

### 消息分区策略
```python
from kafka import KafkaProducer

# 自定义分区器
def my_partitioner(key, all_partitions, available_partitions):
    """
    自定义分区策略：根据 key 的哈希值选择分区
    """
    if key is None:
        return 0  # 没有 key 时默认分配到分区 0
    
    # 根据 key 的哈希值选择分区
    hash_value = hash(key)
    return hash_value % len(all_partitions)

# 使用自定义分区器
producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    partitioner=my_partitioner
)
```

### 消息序列化和反序列化
```python
from kafka import KafkaProducer, KafkaConsumer
import pickle

# 使用 pickle 序列化
producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    value_serializer=lambda v: pickle.dumps(v)
)

# 发送复杂对象
complex_data = {'list': [1, 2, 3], 'dict': {'a': 1, 'b': 2}}
producer.send('test-topic', complex_data)

# 消费者
consumer = KafkaConsumer(
    'test-topic',
    bootstrap_servers=['localhost:9092'],
    value_deserializer=lambda m: pickle.loads(m)
)
```

### 消息压缩
```python
from kafka import KafkaProducer

# 启用消息压缩
producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    compression_type='gzip',  # 可选: 'gzip', 'snappy', 'lz4', 'zstd'
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)
```

## 6. Kafka Streams

Kafka Streams 是 Kafka 提供的流处理库，用于构建实时数据处理应用。

### 简单的 Kafka Streams 应用
```python
from kafka import KafkaConsumer, KafkaProducer
import json

def process_stream():
    """
    简单的流处理：从输入主题读取数据，处理后发送到输出主题
    """
    consumer = KafkaConsumer(
        'input-topic',
        bootstrap_servers=['localhost:9092'],
        value_deserializer=lambda m: json.loads(m.decode('utf-8'))
    )
    
    producer = KafkaProducer(
        bootstrap_servers=['localhost:9092'],
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )
    
    for message in consumer:
        # 处理消息
        processed_data = {
            'original': message.value,
            'processed_at': '2023-05-01',
            'status': 'processed'
        }
        
        # 发送到输出主题
        producer.send('output-topic', processed_data)
        
    producer.flush()
    producer.close()
    consumer.close()
```

## 7. 实际应用场景

### 日志收集系统
```python
import logging
from kafka import KafkaProducer
import json
from datetime import datetime

class KafkaLogHandler(logging.Handler):
    def __init__(self, bootstrap_servers, topic):
        super().__init__()
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        self.topic = topic
    
    def emit(self, record):
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        self.producer.send(self.topic, log_entry)

# 使用自定义日志处理器
logger = logging.getLogger('my_app')
logger.setLevel(logging.INFO)
kafka_handler = KafkaLogHandler(['localhost:9092'], 'app-logs')
logger.addHandler(kafka_handler)

# 记录日志
logger.info('Application started')
```

### 实时数据处理管道
```python
from kafka import KafkaConsumer, KafkaProducer
import json
import time

def real_time_pipeline():
    """
    实时数据处理管道示例
    """
    consumer = KafkaConsumer(
        'raw-data',
        bootstrap_servers=['localhost:9092'],
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        group_id='data-processing-pipeline'
    )
    
    producer = KafkaProducer(
        bootstrap_servers=['localhost:9092'],
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )
    
    for message in consumer:
        raw_data = message.value
        
        # 数据清洗和处理
        processed_data = {
            'id': raw_data.get('id'),
            'value': raw_data.get('value', 0),
            'timestamp': raw_data.get('timestamp', time.time()),
            'status': 'processed'
        }
        
        # 数据验证
        if processed_data['value'] > 0:
            # 发送到下一流水线
            producer.send('processed-data', processed_data)
        
        # 发送告警（如果需要）
        if processed_data['value'] > 1000:
            alert_data = {
                'type': 'high_value_alert',
                'data': processed_data,
                'timestamp': time.time()
            }
            producer.send('alerts', alert_data)

if __name__ == "__main__":
    real_time_pipeline()
```

## 8. 性能优化最佳实践

### 生产者优化
```python
from kafka import KafkaProducer

# 优化生产者性能的配置
producer = KafkaProducer(
    bootstrap_servers=['localhost:9092'],
    batch_size=16384,  # 批量发送大小
    linger_ms=5,       # 延迟等待时间，增加批处理效率
    compression_type='snappy',  # 启用压缩
    retries=3,         # 重试次数
    acks='all',        # 确保所有副本都收到消息
    max_in_flight_requests_per_connection=5  # 并发请求数
)
```

### 消费者优化
```python
from kafka import KafkaConsumer

# 优化消费者性能的配置
consumer = KafkaConsumer(
    'my-topic',
    bootstrap_servers=['localhost:9092'],
    group_id='my-consumer-group',
    auto_offset_reset='latest',  # 从最新消息开始消费
    enable_auto_commit=False,    # 手动提交偏移量以获得更好控制
    max_poll_records=1000,       # 每次拉取的最大记录数
    fetch_max_bytes=52428800,    # 每次拉取的最大字节数
    max_partition_fetch_bytes=1048576  # 每个分区每次拉取的最大字节数
)
```

## 9. 监控和管理

### 查看消费者组状态
```bash
# 列出所有消费者组
bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --list

# 查看特定消费者组详情
bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group my-consumer-group
```

### 重新平衡分区
```bash
# 为现有主题增加分区
bin/kafka-topics.sh --alter --topic my-topic --partitions 5 --bootstrap-server localhost:9092
```

## 10. 故障排除

### 常见问题及解决方案

1. **连接问题**：检查 Kafka 服务器是否启动，网络连接是否正常
2. **消费者滞后**：检查消费者处理速度，优化处理逻辑
3. **消息丢失**：检查确认机制配置，确保使用正确的 acks 设置
4. **性能问题**：调整批量大小、压缩设置、分区数等参数

## 11. 总结

Apache Kafka 是一个强大的分布式流处理平台，适用于各种实时数据处理场景。通过学习和实践，可以构建高吞吐量、低延迟的数据管道和实时应用。