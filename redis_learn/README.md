# Redis 学习测试

这个目录包含 Redis 学习和测试代码。

## 文件说明

- `LearnRedis.md` - Redis 学习笔记，包含 Redis 简介、基本命令、持久化、主从复制等知识
- `redis_test.py` - Redis 基本操作测试代码，涵盖了：
  - 字符串操作
  - 哈希操作
  - 列表操作
  - 集合操作
  - 有序集合操作
  - JSON 操作（需要 RedisJSON 模块）
  - 事务操作
  - 发布/订阅示例
- `redis_advanced_test.py` - Redis 高级功能测试代码，涵盖：
  - 缓存应用示例
  - 会话存储示例
  - 限流应用示例
  - 分布式锁示例
  - 队列应用示例
  - HyperLogLog 应用示例
  - 布隆过滤器模拟
- `example.py` - 异步 Redis 操作封装类，提供连接池管理及常用操作方法
- `config.py` - Redis 配置文件，包含连接信息
- `test.py` - 空白测试文件

## 运行方法

1. 确保 Redis 服务正在运行
2. 安装 Python Redis 客户端库：
   ```bash
   pip install redis
   ```
3. 如果需要测试 JSON 功能，还需要安装 RedisJSON 支持：
   ```bash
   pip install redis-py
   ```

4. 运行基本功能测试：
   ```bash
   python redis_test.py
   ```

5. 运行高级功能测试：
   ```bash
   python redis_advanced_test.py
   ```

## 注意事项

- 请确保 Redis 服务已安装并在默认端口（6379）运行
- JSON 操作需要 Redis 服务器已加载 RedisJSON 模块
- 测试完成后会自动清理创建的键
- `example.py` 提供了异步 Redis 操作的封装，适合高并发场景使用