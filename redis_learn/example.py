import asyncio
from typing import Optional
from redis import asyncio as aioredis
from config import REDIS_CONFIG
from logging import getLogger, FileHandler


def get_logger():
    _logger = getLogger("redis")
    file_handler = FileHandler("redis.log")
    _logger.addHandler(file_handler)
    return _logger


logger = get_logger()


class AsyncRedis:
    def __init__(self, ):
        self.conn_redis: Optional[aioredis.Redis] = None

    async def _create_connection(self):
        pool = aioredis.ConnectionPool(host=REDIS_CONFIG["host"],
                                       port=REDIS_CONFIG["port"],
                                       db=REDIS_CONFIG["db"],
                                       password=REDIS_CONFIG["password"],
                                       max_connections=100)
        # 创建 Redis 客户端，并使用连接池
        redis_client = aioredis.Redis(connection_pool=pool, socket_timeout=2, socket_connect_timeout=2)
        self.conn_redis = redis_client

    async def create_connection(self):
        await self._create_connection()

    async def verity_connection(self):
        try:
            if not self.conn_redis:
                await self.create_connection()
            return await self.conn_redis.ping()
        except Exception as e:
            logger.exception(e)
            return False

    async def hset(self, name, key, value):
        """
        设置哈希表字段的值
        :param name: 哈希表名称
        :param key: 字段名称
        :param value: 字段值
        :return:
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.hset(name, key, value)

    async def hget(self, name, key):
        """
        获取哈希表字段的值
        :param name: 哈希表名称
        :param key: 字段名称
        :return: 字段值
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.hget(name, key)

    async def hgetall(self, name):
        """
        获取哈希表所有字段和值
        :param name: 哈希表名称
        :return: 哈希表所有字段和值
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.hgetall(name)

    async def hscan(self, name, cursor=0, match=None, count=None):
        """
        哈希表扫描
        :param name: 哈希表名称
        :param cursor: 游标，默认值为0
        :param match: 匹配模式，默认值为None
        :param count: 每次扫描的数量，默认值为None
        :return: 游标和哈希表字段和值
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.hscan(name, cursor, match, count)

    async def hdel(self, name, key):
        """
        删除哈希表字段
        :param name: 哈希表名称
        :param key: 字段名称
        :return: 删除的字段数量
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.hdel(name, key)

    async def hlen(self, name):
        """
        获取哈希表字段数量
        :param name: 哈希表名称
        :return: 哈希表字段数量
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.hlen(name)

    async def set(self, key, value, expire=None, nx=False):
        """
        设置键值对
        :param key: 键
        :param value: 值
        :param expire: 过期时间，默认值为None
        :param nx: 如果键不存在才设置，默认值为False
        :return: 设置成功返回True，否则返回False
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.set(key, value, ex=expire, nx=nx)

    async def len(self, name):
        """
        获取列表长度
        :param name: 列表名称
        :return: 列表长度
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.llen(name)

    async def get(self, name):
        """
        获取键对应的值
        :param name: 键
        :return: 值
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.get(name)

    async def lpop(self, name):
        """
        从列表左侧弹出一个元素
        :param name: 列表名称
        :return: 弹出的元素
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.blpop(name)

    async def rpush(self, name, value):
        """
        向列表右侧添加一个元素
        :param name: 列表名称
        :param value: 元素值
        :return: 列表长度
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.rpush(name, value)

    async def lpush(self, name, value):
        """
        向列表左侧添加一个元素
        :param name: 列表名称
        :param value: 元素值
        :return: 列表长度
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.lpush(name, value)

    async def release_connection(self, ):
        """
        释放 Redis 连接
        :return:
        """
        if not await self.verity_connection():
            await self.create_connection()
        await self.conn_redis.connection_pool.disconnect()

    async def delete_key(self, name):
        """
        删除键
        :param name: 键
        :return:
        """
        if not await self.verity_connection():
            await self.create_connection()
        await self.conn_redis.delete(name)

    async def zset(self, name, value, score):
        """
        添加有序集合元素
        :param name: 有序集合名称
        :param value: 元素值
        :param score: 元素分数
        :return:
        """
        if not await self.verity_connection():
            await self.create_connection()
        await self.conn_redis.zadd(name, {value: score})

    async def pipeline(self):
        """
        创建 Redis 管道
        :return: 管道对象
        """
        if not await self.verity_connection():
            await self.create_connection()
        return self.conn_redis.pipeline()

    async def zget(self, name, value):
        """
        获取有序集合元素分数
        :param name: 有序集合名称
        :param value: 元素值
        :return: 元素分数
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.zscore(name, value)

    async def zadd(self, name, value, score):
        """
        添加有序集合元素分数
        :param name: 有序集合名称
        :param value: 元素值
        :param score: 元素分数
        :return:
        """
        if not await self.verity_connection():
            await self.create_connection()
        await self.conn_redis.zadd(name, {value: score})

    async def zcard(self, name):
        """
        获取有序集合元素数量
        :param name: 有序集合名称
        :return: 有序集合元素数量
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.zcard(name)

    async def zrem(self, name, value):
        """
        删除有序集合元素
        :param name: 有序集合名称
        :param value: 元素值
        :return: 删除的元素数量
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.zrem(name, value)

    async def zrange(self, name, start=0, end=-1, withscores=False):
        """
        获取有序集合元素范围
        :param name: 有序集合名称
        :param start: 起始索引，默认值为0
        :param end: 结束索引，默认值为-1（表示最后一个元素）
        :param withscores: 是否返回元素分数，默认值为False
        :return: 有序集合元素范围
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.zrange(name, start, end, withscores=withscores)

    async def sadd(self, name, value):
        """
        添加集合元素
        :param name: 集合名称
        :param value: 元素值
        :return:
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.sadd(name, value)

    async def srem(self, name, value):
        """
        删除集合元素
        :param name: 集合名称
        :param value: 元素值
        :return: 删除的元素数量
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.srem(name, value)

    async def sismember(self, name, value):
        """
        返回是否是集合成员
        :param name: 集合名称
        :param value: 元素值
        :return: 集合元素
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.sismember(name, value)

    async def smembers(self, name):
        """
        获取集合元素
        :param name: 集合名称
        :return: 集合元素
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.smembers(name)

    async def sdiff(self, name, *other_names):
        """
        获取两个集合的差集
        :param name: 集合名称
        :param other_names: 其他集合名称
        :return: 差集元素
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.sdiff(name, *other_names)

    async def spop(self, name):
        """
        随机弹出集合元素
        :param name: 集合名称
        :return: 随机弹出的元素
        """
        if not await self.verity_connection():
            await self.create_connection()
        return await self.conn_redis.spop(name)


async def main():
    redis = AsyncRedis()
    pipeline = await redis.pipeline()

if __name__ == '__main__':
    asyncio.run(main())
