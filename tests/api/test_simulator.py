#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/7/16
# @function: 模拟机台操作
# @version : V1
import allure
import pytest
from config.path_config import BASE_DIR
from tests.common.assert_helper import AssertHelper
from api_clients.simulator_tools import Simulator
from utils.files_handle import load_data_from_yaml, cope_yaml_data, FilesHandle

asserttool = AssertHelper()
yaml_msg = load_data_from_yaml(rf"{BASE_DIR}\case_data\simulator_data.yaml")['test_cases_simulator']

class TestSimulator:

    @allure.story(yaml_msg['manage_simulator']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "manage_simulator"))
    @pytest.mark.run(order=10)
    def test_manage_simulator(self, case):
        sim = Simulator(case["分组"], case["设备"])
        if not sim.group_id:
            with allure.step("新增分组"):
                sim.add_group(case["分组"])

        if not sim.device_id:
            with allure.step("新增设备"):
                sim.add_device(case["设备信息"])

        with allure.step("启动模拟机"):
            sim.device_start()

    @allure.story(yaml_msg['eqp_auto_collect']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "eqp_auto_collect"))
    @pytest.mark.run(order=28)
    def test_collect(self, case):
        sim = Simulator(case["分组"], case["设备"])
        lasttime = case.get("持续时间")
        sendtimes = case.get("发送次数", 1)
        intervaltime = 5 if case.get("发送间隔") is None else case["发送间隔"]
        col_type = case.get("采集方式")

        with allure.step("发送AUTO采集消息"):
            startmessage = FilesHandle.get_secs_message(rf"{case['开始消息']}")
            stopmessage = FilesHandle.get_secs_message(rf"{case['结束消息']}")
            sim.send_secs(msgtype=col_type, startmessage=startmessage, stopmessage=stopmessage, lasttime=lasttime,
                          sendtimes=sendtimes, intervaltime=intervaltime)
