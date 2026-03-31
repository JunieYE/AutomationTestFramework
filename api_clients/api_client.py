#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/2/19
# @function: 核心API客户端功能
# @version : V1
import requests
from loguru import logger
from requests.adapters import HTTPAdapter, Retry
from config.global_vars import GLOBAL_VARS


class APIClient:
    """封装 API 请求，支持 session 复用、自动登录、错误处理和日志记录"""

    def __init__(self, session):
        self.session = session
        self.base_url = GLOBAL_VARS["api_base_url"]

    def _configure_retries(self):
        """配置请求失败重试机制"""
        retries = Retry(
            total=3,  # 失败最多重试 3 次
            backoff_factor=1,  # 失败后等待 1s, 2s, 4s...
            status_forcelist=[500, 502, 503, 504]  # 这些状态码触发重试
        )
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def request(self, method, endpoint, **kwargs):
        """通用请求方法，自动处理错误"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()  # 如果状态码是 4xx/5xx，会抛出异常
            # logger.info(f"🔹 {method} {url} - {response.status_code}")
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ 请求失败: {method} {url} - 错误: {e}")
            return None

    def get(self, endpoint, params=None, proxies=None):
        """GET 请求"""
        return self.request("GET", endpoint, params=params, proxies=proxies)

    def post(self, endpoint, data=None, json=None, proxies=None):
        """POST 请求"""
        return self.request("POST", endpoint, data=data, json=json, proxies=proxies)

    def put(self, endpoint, data=None, json=None):
        """PUT 请求"""
        return self.request("PUT", endpoint, data=data, json=json)

    def delete(self, endpoint):
        """DELETE 请求"""
        return self.request("DELETE", endpoint)

    def logout(self):
        """登出 API"""
        logout_url = f"{self.base_url}/logout"
        response = self.session.post(logout_url)
        if response.status_code == 200:
            logger.info("✅ 退出登录成功")
        else:
            logger.error(f"❌ 退出登录失败: {response.text}")
