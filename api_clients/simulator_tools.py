#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/7/16
# @function: 模拟器功能
# @version : V1
import json
from time import sleep
import datetime
import requests
from loguru import logger
from config.global_vars import GLOBAL_VARS
from utils.files_handle import upload_file_multipart


class Simulator:

    def __init__(self, group, device_name):
        self.headers = {'Content-Type': 'application/json'}
        self.eqp_url = GLOBAL_VARS['simulator_server']+"/equipment"
        self.group_id = None
        self.device_id = None

        self.get_equipment_info(group, device_name)

    def get_equipment_info(self, group, device_name):
        """
        查询模拟器信息
        :param group: 分组
        :param device_name: 设备名称
        """
        group_list = requests.post(f"{self.eqp_url}/group/list-all").json()['data']
        for group_item in group_list:
            if group_item["groupName"] == group:
                self.group_id = group_item["id"]
                for device_item in group_item["equipmentList"]:
                    if device_item["deviceName"] == device_name:
                        self.device_id = device_item["id"]
                        break
                break

    def add_group(self, group):
        """
        添加分组
        :param group: 分组名称
        """
        r = requests.put(f"{self.eqp_url}/group/save", json={"groupName": group})
        self.group_id = r.json()['data']['id']

    def add_device(self, device_info):
        """
        添加设备
        :param device_info: 设备信息
        """
        payload = {
            "deviceId": device_info["Device ID"],
            "deviceName": device_info["Device Name"],
            "groupId": self.group_id
        }
        r = requests.put(f"{self.eqp_url}/info/save", json=payload)
        self.device_id = r.json()['data']['id']
        self.edit_device(device_info['hsms'])

        if file_path := device_info.get("参数文件"):
            upload_file_multipart(f"{self.eqp_url}/{self.device_id}/svid/import", rf"{file_path}")

    def edit_device(self, hsms_info):
        """
        hsms配置
        :param hsms_info: hsms配置信息
        """
        if not self.device_id:
            logger.error("虚拟机台不存在，请先创建。即将退出采集...")
            return

        hsms_info["equipmentId"] = self.device_id
        requests.put(f"{self.eqp_url}/hsms/save", json=hsms_info)

    def device_start(self):
        """
        启动设备
        """
        if not self.device_id:
            logger.error("虚拟机台不存在，请先创建。即将退出采集...")
            return

        requests.post(f"{self.eqp_url}/{self.device_id}/hsms/start")

    def device_stop(self):
        """
        停止设备
        """
        if not self.device_id:
            logger.error("虚拟机台不存在，请先创建。即将退出采集...")
            return

        requests.post(f"{self.eqp_url}/{self.device_id}/hsms/stop")

    def send_secs(self, **kwargs):
        """
        发送secs消息、自动采集，目前支持AUTO、AUTO_TRACE、ERDC采集以及发送普通消息
        :param kwargs:
        """
        if not self.device_id:
            logger.error("虚拟机台不存在，请先创建。即将退出采集...")
            return

        device_url = f"{self.eqp_url}/{self.device_id}/hsms/send"

        if kwargs["msgtype"] == "AUTO":
            for key in ["startmessage", "stopmessage"]:
                if key not in kwargs.keys():
                    logger.error("❌ 缺少必填内容，退出采集")
                    return
            for i in range(kwargs["sendtimes"]):
                start = requests.post(url=device_url, data=json.dumps(kwargs["startmessage"]), headers=self.headers)
                if start.json().get("msg") == "操作成功":
                    logger.info("📟 " + str(datetime.datetime.now()) + "：第{}次采集开始".format(i + 1))
                else:
                    logger.error(
                        "❌ " + str(datetime.datetime.now()) + "：采集开始失败，即将退出本次采集。   msg：{}".format(
                            start.json().get("msg")))
                    continue
                sleep(kwargs["lasttime"])
                end = requests.post(url=device_url, data=json.dumps(kwargs["stopmessage"]), headers=self.headers)
                if end.json().get("msg") == "操作成功":
                    logger.info("📟 " + str(datetime.datetime.now()) + "：第{}次采集结束".format(i + 1))
                    if i + 1 == kwargs["sendtimes"]:
                        kwargs["intervaltime"] = 0
                    sleep(kwargs["intervaltime"])
                else:
                    logger.error("❌ " + str(datetime.datetime.now()) + "：采集结束失败，采集超时。   msg：{}".format(
                        end.json().get("msg")))
        elif kwargs["msgtype"] == "ERDC":
            if "erdcmessage" not in kwargs.keys():
                logger.error("❌ 缺少必填内容，退出采集")
                return
            for i in range(kwargs["sendtimes"]):
                erdc = requests.post(url=device_url, data=json.dumps(kwargs["erdcmessage"]), headers=self.headers)
                if erdc.json().get("msg") == "操作成功":
                    logger.info("📟 " + str(datetime.datetime.now()) + "：第{}次ERDC采集完成".format(i + 1))
                else:
                    logger.error("❌ " + str(datetime.datetime.now()) + "：采集失败，即将退出本次采集。   msg：{}".format(
                        erdc.json().get("msg")))
                    continue
                if i + 1 == kwargs["sendtimes"]:
                    kwargs["intervaltime"] = 0
                sleep(kwargs["intervaltime"])
        elif kwargs["msgtype"] == "NORMAL":
            if "normessage" not in kwargs.keys():
                logger.error("❌ 缺少必填内容，退出发送")
                return
            for i in range(kwargs["sendtimes"]):
                res = requests.post(url=device_url, data=json.dumps(kwargs["normessage"]), headers=self.headers)
                if res.json().get("msg") == "操作成功":
                    logger.info("📟 " + str(datetime.datetime.now()) + "：消息发送成功！")
                else:
                    logger.error(
                        "❌ " + str(datetime.datetime.now()) + "：消息发送失败。   msg：{}".format(res.json().get("msg")))
                    continue
                if i + 1 == kwargs["sendtimes"]:
                    kwargs["intervaltime"] = 0
                sleep(kwargs["intervaltime"])
        else:
            logger.error("❌ 消息类型不正确，请重新输入！")
