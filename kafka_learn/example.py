import asyncio
import sys
import os

from logging import getLogger, FileHandler, StreamHandler
from typing import Optional

from confluent_kafka import Consumer, KafkaError, Message, Producer

from config import KAFKA_CONFIG


def get_logger():
    _logger = getLogger("kafka")
    file_handler = FileHandler("kafka.log")
    _logger.addHandler(StreamHandler(stream=sys.stdout))
    _logger.addHandler(file_handler)
    _logger.setLevel("DEBUG")

    return _logger


logger = get_logger()


class ConsumerClient:
    def __init__(self, ):
        self.broker = KAFKA_CONFIG["ip_port"]
        self.group_id: Optional[str] = None
        self.topic = KAFKA_CONFIG["topic"]
        self.auto_offset_reset = KAFKA_CONFIG["auto_offset_reset"]
        self.max_poll_interval_ms = KAFKA_CONFIG["max_poll_interval_ms"]
        self.max_poll_records = KAFKA_CONFIG["max_poll_records"]
        self.consumer: Optional[Consumer] = None

    def _create_consumer(self):
        conf = {
            'bootstrap.servers': self.broker,
            'group.id': self.group_id,
            'auto.offset.reset': self.auto_offset_reset,
            'max.poll.interval.ms': self.max_poll_interval_ms,
        }
        c = Consumer(conf)
        c.subscribe([self.topic])
        logger.info("subscribe topic %s", self.topic)
        return c

    async def consumer_message(self) -> tuple[int, Optional[Message], str]:
        while True:
            msg = await asyncio.to_thread(self.consumer.poll, 1.0)
            if msg is None:
                continue
            break
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                return 2, None, "msg: is None, empty data  "
            else:
                return 3, None, f"msg: is {msg},  error info: {msg.error()}"
        self.commit()
        return 4, msg, f"pull message is success OK "

    def commit(self):
        self.consumer.commit()


class ProducerClient:
    def __init__(self):
        self.broker = KAFKA_CONFIG["ip_port"]
        self.auto_offset_reset = KAFKA_CONFIG["auto_offset_reset"]
        self.producer = self._create_producer()
        self.topics = KAFKA_CONFIG["topic"]

    def _create_producer(self):
        conf = {
            'bootstrap.servers': self.broker,
            'client.id': os.getpid(),
            'error_cb': self._error_callback,
            # fixme 默认是1mb ，不建议开启这个参数
        }
        return Producer(conf)

    def send_message(self, content_id, message_data, topic):
        self.producer.produce(topic, key=content_id, value=message_data, callback=self.delivery_report)
        self.producer.poll(0)
        self.producer.flush()
        return True

    @staticmethod
    def delivery_report(err, msg: Message):
        if err is not None:
            logger.exception(f"Message Delivery Failed :{err} msg {msg}")
        else:
            logger.info(
                'Message delivered to {} [{}] offset: {} key: {}'.format(msg.topic(), msg.partition(), msg.offset(),
                                                                         msg.key()))

    @staticmethod
    def _error_callback(err):
        logger.info(f" Error {err}")
