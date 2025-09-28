#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Redis 学习测试代码
包含基本的 Redis 操作示例
"""

import redis
import time
import json

class RedisTest:
    def __init__(self, host='localhost', port=6379, db=0):
        """
        初始化 Redis 连接
        """
        try:
            self.r = redis.Redis(host=host, port=port, db=db, decode_responses=True)
            # 测试连接
            self.r.ping()
            print("成功连接到 Redis 服务器")
        except redis.ConnectionError:
            print("无法连接到 Redis 服务器，请确保 Redis 服务已启动")
            raise

    def string_operations(self):
        """
        字符串操作示例
        """
        print("\n=== 字符串操作 ===")
        
        # SET 和 GET
        self.r.set('name', 'Redis学习者')
        name = self.r.get('name')
        print(f"设置 name: 'Redis学习者', 获取结果: {name}")
        
        # SETEX - 设置带过期时间的键
        self.r.setex('temp_key', 10, '临时数据')
        print(f"设置带过期时间的键: temp_key = '临时数据', 10秒后过期")
        
        # INCR/DECR - 数值操作
        self.r.set('counter', 0)
        self.r.incr('counter')
        self.r.incr('counter', 5)
        counter = self.r.get('counter')
        print(f"计数器操作后值: {counter}")
        
        # MSET/MGET - 批量操作
        self.r.mset({'key1': 'value1', 'key2': 'value2', 'key3': 'value3'})
        values = self.r.mget(['key1', 'key2', 'key3'])
        print(f"批量获取: {values}")

    def hash_operations(self):
        """
        哈希操作示例
        """
        print("\n=== 哈希操作 ===")
        
        # HSET/HGET
        self.r.hset('user:1001', mapping={'name': '张三', 'age': 25, 'city': '北京'})
        name = self.r.hget('user:1001', 'name')
        print(f"用户1001姓名: {name}")
        
        # HGETALL
        user_info = self.r.hgetall('user:1001')
        print(f"用户1001所有信息: {user_info}")
        
        # HINCRBY
        self.r.hincrby('user:1001', 'age', 1)
        new_age = self.r.hget('user:1001', 'age')
        print(f"用户年龄增加1后: {new_age}")

    def list_operations(self):
        """
        列表操作示例
        """
        print("\n=== 列表操作 ===")
        
        # LPUSH/RPUSH
        self.r.delete('my_list')  # 清空列表
        self.r.lpush('my_list', 'item1', 'item2', 'item3')
        self.r.rpush('my_list', 'item4')
        
        # LRANGE
        items = self.r.lrange('my_list', 0, -1)
        print(f"列表所有元素: {items}")
        
        # LPOP/RPOP
        left_item = self.r.lpop('my_list')
        right_item = self.r.rpop('my_list')
        print(f"LPOP: {left_item}, RPOP: {right_item}")
        print(f"剩余元素: {self.r.lrange('my_list', 0, -1)}")

    def set_operations(self):
        """
        集合操作示例
        """
        print("\n=== 集合操作 ===")
        
        # SADD
        self.r.delete('my_set')
        self.r.sadd('my_set', 'member1', 'member2', 'member3')
        members = self.r.smembers('my_set')
        print(f"集合成员: {members}")
        
        # SISMEMBER
        is_member = self.r.sismember('my_set', 'member1')
        print(f"'member1' 是否在集合中: {is_member}")
        
        # 集合运算
        self.r.sadd('set_a', 'a', 'b', 'c')
        self.r.sadd('set_b', 'b', 'c', 'd')
        intersection = self.r.sinter('set_a', 'set_b')
        print(f"set_a 和 set_b 的交集: {intersection}")

    def sorted_set_operations(self):
        """
        有序集合操作示例
        """
        print("\n=== 有序集合操作 ===")
        
        # ZADD
        self.r.delete('leaderboard')
        scores = {'player1': 100, 'player2': 250, 'player3': 150, 'player4': 300}
        self.r.zadd('leaderboard', scores)
        
        # ZRANGE
        top_players = self.r.zrange('leaderboard', 0, -1, withscores=True)
        print(f"排行榜 (升序): {top_players}")
        
        # ZREVRANGE
        top_players_desc = self.r.zrevrange('leaderboard', 0, -1, withscores=True)
        print(f"排行榜 (降序): {top_players_desc}")
        
        # ZSCORE
        player2_score = self.r.zscore('leaderboard', 'player2')
        print(f"player2 的分数: {player2_score}")

    def json_operations(self):
        """
        JSON 操作示例（需要 RedisJSON 模块）
        """
        print("\n=== JSON 操作 ===")
        try:
            # 尝试使用 JSON 操作
            user_data = {
                "id": 1,
                "name": "李四",
                "age": 30,
                "address": {
                    "city": "上海",
                    "district": "浦东"
                },
                "hobbies": ["读书", "游泳", "编程"]
            }
            
            self.r.json().set('user:1002', '$', user_data)
            retrieved_user = self.r.json().get('user:1002')
            print(f"JSON 用户数据: {retrieved_user}")
            
            # 获取嵌套字段
            city = self.r.json().get('user:1002', '$.address.city')[0] if self.r.json().get('user:1002', '$.address.city') else None
            print(f"用户城市: {city}")
            
        except Exception as e:
            print(f"RedisJSON 模块可能未安装或不可用: {e}")

    def transaction_example(self):
        """
        事务操作示例
        """
        print("\n=== 事务操作 ===")
        
        pipe = self.r.pipeline()
        pipe.set('transaction_key1', 'value1')
        pipe.set('transaction_key2', 'value2')
        pipe.get('transaction_key1')
        pipe.get('transaction_key2')
        result = pipe.execute()
        
        print(f"事务执行结果: {result}")

    def pubsub_example(self):
        """
        发布/订阅示例
        """
        print("\n=== 发布/订阅示例 ===")
        
        # 这部分代码展示如何使用发布/订阅功能
        def subscriber():
            pubsub = self.r.pubsub()
            pubsub.subscribe('channel1')
            
            count = 0
            for message in pubsub.listen():
                if message['type'] == 'message':
                    print(f"收到消息: {message['data']}")
                    count += 1
                    if count >= 1:  # 只接收一条消息就退出
                        break
            pubsub.close()
        
        # 发送消息
        self.r.publish('channel1', 'Hello Redis Pub/Sub!')
        print("已发送消息到 channel1")

    def cleanup(self):
        """
        清理测试数据
        """
        print("\n=== 清理测试数据 ===")
        keys_to_delete = [
            'name', 'temp_key', 'counter', 'my_list', 'my_set', 
            'set_a', 'set_b', 'leaderboard', 'transaction_key1', 
            'transaction_key2', 'user:1001', 'user:1002'
        ]
        for key in keys_to_delete:
            self.r.delete(key)
        print("清理完成")

    def run_all_tests(self):
        """
        运行所有测试
        """
        print("开始 Redis 学习测试...")
        
        self.string_operations()
        self.hash_operations()
        self.list_operations()
        self.set_operations()
        self.sorted_set_operations()
        self.json_operations()
        self.transaction_example()
        self.pubsub_example()
        
        self.cleanup()
        
        print("\nRedis 测试完成！")

def main():
    """
    主函数
    """
    try:
        redis_test = RedisTest()
        redis_test.run_all_tests()
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        print("请确保 Redis 服务正在运行")

if __name__ == "__main__":
    main()