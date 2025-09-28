# Redis 学习笔记

## 1. Redis 简介

Redis是一个开源的内存数据结构存储系统，可以用作数据库、缓存和消息中间件。它支持多种数据结构，如字符串（strings）、哈希（hashes）、列表（lists）、集合（sets）、有序集合（sorted sets）等。

### 主要特性
- **高性能**: Redis 将数据存储在内存中，因此读写速度极快。
- **丰富的数据结构**: 支持多种数据结构，满足不同的业务场景需求。
- **持久化**: 提供 RDB 和 AOF 两种持久化机制，确保数据不丢失。
- **主从复制**: 支持主从复制，提高数据安全性和读取性能。
- **高可用**: 通过 Redis Sentinel 实现故障转移，通过 Redis Cluster 实现分布式。
- **原子性**: Redis 的所有操作都是原子性的，可以确保并发访问下的数据一致性。

## 2. 基本命令

### 字符串（Strings）
- `SET key value`: 设置键值对。
- `GET key`: 获取键的值。
- `INCR key`: 对键的值进行自增。
- `DECR key`: 对键的值进行自减。
- `EXPIRE key seconds`: 设置键的过期时间。

### 哈希（Hashes）
- `HSET key field value`: 设置哈希表中的字段和值。
- `HGET key field`: 获取哈希表中字段的值。
- `HGETALL key`: 获取哈希表中所有字段和值。

### 列表（Lists）
- `LPUSH key value`: 将一个或多个值插入到列表头部。
- `RPUSH key value`: 将一个或多个值插入到列表尾部。
- `LPOP key`: 移除并返回列表头部的元素。
- `RPOP key`: 移除并返回列表尾部的元素。

### 集合（Sets）
- `SADD key member`: 向集合中添加一个或多个成员。
- `SMEMBERS key`: 返回集合中的所有成员。
- `SISMEMBER key member`: 判断成员是否存在于集合中。

### 有序集合（Sorted Sets）
- `ZADD key score member`: 向有序集合中添加一个或多个成员，或更新已存在成员的分数。
- `ZRANGE key start stop`: 返回有序集合中指定范围的成员。
- `ZSCORE key member`: 返回有序集合中成员的分数。

## 4. 持久化

### RDB（Redis Database）
RDB 是 Redis 默认的持久化方式，它会在指定的时间间隔内，将内存中的数据集快照写入磁盘。RDB 文件是一个经过压缩的二进制文件，适合做备份和灾难恢复。

## 5. 主从复制

Redis 支持主从复制，主节点（master）负责处理写操作，从节点（slave）负责处理读操作。主节点会将其数据同步到从节点，确保从节点的数据与主节点保持一致。



## 8. Python 与 Redis

Python 可以通过 `redis-py` 库与 Redis 进行交互。首先需要安装 `redis` 库：
```bash
pip install redis
```

### 连接 Redis
```python
import redis

# 创建 Redis 连接
r = redis.Redis(host='localhost', port=6379, db=0)

# 设置键值对
r.set('key', 'value')

# 获取键的值
value = r.get('key')
print(value)
```

## 9. 总结

Redis 是一个功能强大且易于使用的内存数据结构存储系统，适用于多种场景，如缓存、会话管理、消息队列等。通过学习 Redis，可以更好地理解和应用大数据相关技术。
