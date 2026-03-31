#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/7/8
# @function: kafka数据处理
# @version : V1
# !/usr/bin/env python3
# -*- coding: utf-8 -*-
from loguru import logger
from confluent_kafka import Producer, Consumer, KafkaError, KafkaException
import os
import signal
import time
import struct
import uuid
from config.global_vars import GLOBAL_VARS


class Kafka:

    def __init__(self, topic):
        # Kafka 配置
        self.KAFKA_CONFIG = {
            'bootstrap.servers': GLOBAL_VARS['kafka_servers'],
            # 安全配置示例
            # 'security.protocol': 'SASL_SSL',
            # 'sasl.mechanisms': 'PLAIN',
            # 'sasl.username': 'your_username',
            # 'sasl.password': 'your_password',
            # 'ssl.ca.location': '/path/to/ca-cert.pem',
        }

        # 生产者配置
        self.PRODUCER_CONFIG = {
            **self.KAFKA_CONFIG,
            'acks': 'all',
            'retries': 3,
            'linger.ms': 5,
            'batch.size': 16384,
        }

        # 消费者配置
        self.CONSUMER_CONFIG = {
            **self.KAFKA_CONFIG,
            'group.id': GLOBAL_VARS['group_id'],
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': False,
        }

        self.topic = topic
        self.partition_num = None

    @staticmethod
    def _delivery_report(err, msg):
        """处理消息发送结果"""
        if err is not None:
            logger.error(f'消息发送失败: {err}')
        else:
            logger.info(f'消息发送成功: 主题={msg.topic()}, 分区={msg.partition()}, 偏移量={msg.offset()}')

    def _produce_message(self, producer: Producer, content: str, key=None):
        """
        生产消息
        :param producer: 生产者
        :param content: 消息内容
        :param key: 业务键（message key）
        """
        try:
            if not self.partition_num:
                self.partition_num = self._get_partition_num(producer, self.topic)
            partition = self._calculate_partition(key, self.partition_num) if key else 0

            timestamp_ms = int(time.time() * 1000)
            headers = [
                ('message-id', f'test-{timestamp_ms}'),
                ('partition-total', '1'),
                ('partition-index', '1'),
                ('id', str(uuid.uuid4()))
            ]

            producer.produce(
                self.topic, content.encode('utf-8'),
                callback=self._delivery_report,
                headers=headers,
                partition=partition
            )
            producer.poll(0)
        except Exception as e:
            logger.error(f"发送失败: {e}")

    def _run_batch_producer(self, file_list: list[str], delay: float = 0.5, key=None):
        """批量从文件中生产消息"""
        if not file_list:
            logger.warning("文件列表为空，未发送消息")
            return
        producer = Producer(self.PRODUCER_CONFIG)
        for file_path in file_list:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                self._produce_message(producer, content, key)
                time.sleep(delay)
            except Exception as e:
                logger.error(f"文件 {file_path} 发送失败: {e}")
        producer.flush()
        logger.info(f"共发送 {len(file_list)} 条消息")

    @staticmethod
    def _process_message(message):
        """处理接收到的消息"""
        try:
            logger.info(
                f'处理消息: 主题={message.topic()}, 分区={message.partition()}, 偏移量={message.offset()}'
            )
            # 模拟业务处理
            time.sleep(0.1)
            return True
        except Exception as e:
            logger.error(f'处理消息失败: {e}')
            return False

    def _run_batch_consumer(self, batch_size=10):
        """批量消费消息"""
        consumer = Consumer(self.CONSUMER_CONFIG)
        running = True
        success_count = 0

        def signal_handler(sig, _):
            nonlocal running
            logger.info(f"[消费者] 收到终止信号 {sig}, 正在退出...")
            running = False

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        try:
            consumer.subscribe([self.topic])
            logger.info(f"[消费者] 已订阅主题: {self.topic}")

            while running:
                msg = consumer.poll(timeout=1.0)
                if msg is None:
                    continue
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        logger.debug(f"[消费者] 到达分区末尾: {msg.topic()} [{msg.partition()}]")
                    else:
                        logger.error(f"[消费者] 消息错误: {msg.error()}")
                    continue

                if self._process_message(msg):
                    success_count += 1
                    if success_count % batch_size == 0:
                        try:
                            consumer.commit(message=msg)
                            logger.debug(
                                f"[消费者] 已提交[分区]：{msg.partition()}，[偏移量]: {msg.offset()}"
                            )
                        except KafkaException as e:
                            logger.warning(f"[消费者] 提交偏移量失败: {e}")

        except Exception as e:
            logger.exception(f"[消费者] 异常: {e}")

        finally:
            if success_count > 0:
                try:
                    consumer.commit()
                    logger.info("[消费者] 提交所有偏移量成功")
                except Exception as e:
                    logger.warning(f"[消费者] 最后提交偏移量失败: {e}")
            consumer.close()
            logger.info("消费者已退出")

    def kafka_run(self, mode="生产者", message_dir=None, delay=1.0, key=None):
        """
        运行kafka
        :param mode: 运行模式（生产者、消费者、全部）
        :param message_dir: 产生消息的文件目录
        :param delay: 消息延迟
        :param key: 业务键（message key）
        :return:
        """
        if mode not in ["生产者", "消费者", "全部"]:
            logger.error("模式无效，仅支持 [生产者] / [消费者] / [全部]")
            return

        file_list = []
        if message_dir and os.path.isdir(message_dir):
            file_list = sorted(
                os.path.join(message_dir, f)
                for f in os.listdir(message_dir)
                if f.endswith(".txt")
            )

        if mode in ["生产者", "全部"]:
            self._run_batch_producer(file_list, delay, key)

        if mode in ["消费者", "全部"]:
            self._run_batch_consumer(3)

    @staticmethod
    def _murmur2_hash(key: bytes) -> int:
        """
        使用 Murmur2 算法计算哈希值（与 Kafka 内部实现一致）
        """
        seed = 0x9747B28C
        m = 0x5BD1E995
        r = 24

        length = len(key)
        h = seed ^ length

        rounded_end = length & 0xFFFFFFFC
        for i in range(0, rounded_end, 4):
            k = struct.unpack('<I', key[i:i + 4])[0]
            k = (k * m) & 0xFFFFFFFF
            k ^= k >> r
            k = (k * m) & 0xFFFFFFFF
            h = (h * m) & 0xFFFFFFFF
            h ^= k

        if rounded_end != length:
            remaining = length - rounded_end
            if remaining >= 3:
                h ^= key[rounded_end + 2] << 16
            if remaining >= 2:
                h ^= key[rounded_end + 1] << 8
            if remaining >= 1:
                h ^= key[rounded_end]
            h = (h * m) & 0xFFFFFFFF

        h ^= h >> 13
        h = (h * m) & 0xFFFFFFFF
        h ^= h >> 15

        return h & 0xFFFFFFFF

    def _calculate_partition(self, key: str, num_partitions: int) -> int:
        """
        根据 key 计算 Kafka 分区（与 Kafka 客户端逻辑一致）
        """
        key_bytes = str(key).encode('utf-8')
        hash_value = self._murmur2_hash(key_bytes)
        return (hash_value & 0x7FFFFFFF) % num_partitions

    @staticmethod
    def _get_partition_num(producer, topic):
        metadata = producer.list_topics(topic)
        topic_metadata = metadata.topics[topic]
        num_partitions = len(topic_metadata.partitions)
        logger.info(f"主题 {topic} 共有 {num_partitions} 个分区")
        return num_partitions
