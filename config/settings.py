#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/2/19
# @function: 存放全局配置
# @version : V1
import configparser
import os

config_path = os.path.join(os.path.dirname(__file__), "config.ini")
config = configparser.ConfigParser()
config.read(config_path, "utf-8")

# ===================== #
# 📌 测试数据相关配置
# ===================== #
ENV = {}
for env_key in ["TEST", "PRO", "DEV"]:
    if config.has_section(env_key):
        configs = dict(config.items(env_key))
        ENV[env_key.lower()] = configs

# ===================== #
# 📌 pytest 相关配置
# ===================== #
class RunConfig:
    # 浏览器类型
    driver_type = config["PYTEST"]["driver_type"]
    # 失败重跑次数
    reruns = config["PYTEST"]["reruns"]
    # 失败重跑间隔时间
    reruns_delay = config["PYTEST"]["reruns_delay"]
    # 当达到最大失败数，停止执行
    max_fail = config["PYTEST"]["max_fail"]
    # 指定日志收集级别
    log_level = config["PYTEST"]["log_level"]
    """
    支持的日志级别：
        TRACE: 最低级别的日志级别，用于详细追踪程序的执行。
        DEBUG: 用于调试和开发过程中打印详细的调试信息。
        INFO: 提供程序执行过程中的关键信息。
        SUCCESS: 用于标记成功或重要的里程碑事件。
        WARNING: 表示潜在的问题或不符合预期的情况，但不会导致程序失败。
        ERROR: 表示错误和异常情况，但程序仍然可以继续运行。
        CRITICAL: 表示严重的错误和异常情况，可能导致程序崩溃或无法正常运行。
    """

# ===================== #
# 📌 测试报告 相关配置
# ===================== #
REPORT_TITLE = config["REPORT"]["report_title"]
PROJECT = config["REPORT"]["project"]
TESTER = config["REPORT"]["tester"]
DEPARTMENT = config["REPORT"]["department"]
