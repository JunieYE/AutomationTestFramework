#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/2/19
# @function: 管理 API 和 UI 的登录会话
# @version : V1
import requests
from loguru import logger
from requests.adapters import HTTPAdapter, Retry
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from config.global_vars import GLOBAL_VARS
from ui_pages.base_ui import BaseUI
from utils.data_handle import aes_encrypt_cbc
from utils.get_driver import GetDriver

proxies = {"http": "http://127.0.0.1:8888", "https": "http://127.0.0.1:8888"}

class AuthManager:
    """管理 API 和 UI 的登录会话"""

    def __init__(self, username, password, account_type, tenantcode, sitecode=None, factorycode=None):
        key = "1234123412ABCDEF"  # 16字节 key
        iv = "ABCDEF1234123412"  # 16字节 IV（偏移量）
        password_encode = aes_encrypt_cbc(key, iv, password)

        self.base_url = GLOBAL_VARS["api_base_url"]
        self.session = requests.Session()
        self._configure_retries()
        self.account_type = account_type
        self.username = username
        self.password = password_encode
        self.tenantcode = tenantcode
        self.sitecode = sitecode
        self.factorycode = factorycode
        self.authenticate()  # 初始化时自动登录

    def _configure_retries(self):
        """配置失败重试机制"""
        retries = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def authenticate(self):
        try:
            payload = {
                "username": self.username,
                "password": self.password,
                "tenantCode": self.tenantcode,
                "accountType": self.account_type,
                "language": "zh-CN"
            }

            if self.account_type == "USER":
                payload["siteCode"] = self.sitecode
                payload["factoryCode"] = self.factorycode

            self._make_login_request(payload)
            self._handle_session_cookie()
            logger.info(f"✅ {self.account_type} {self.username}登录成功")

        except Exception as e:
            logger.error(f"❌ {self.account_type} {self.username}登录失败: {e}")
            raise

    def _make_login_request(self, payload):
        """执行登录请求并验证响应"""
        try:
            res = self.session.post(f"{self.base_url}/uaa/login", params=payload)
            res.raise_for_status()
            res_json = res.json()

            if res_json.get("msg") != "登录成功":
                raise Exception(f"API 返回失败: {res_json}")

            return res

        except requests.RequestException as e:
            raise Exception(f"请求失败: {e}")
        except ValueError:
            raise Exception("响应解析失败")

    def _handle_session_cookie(self):
        """处理SESSION cookie逻辑"""
        try:
            res = self.session.get(f"{self.base_url}/security/accountMgts/getLoggedInUser")
            res.raise_for_status()

        except requests.RequestException as e:
            raise Exception(f"SESSION获取失败: {e}")

    def get_session(self):
        """获取共享 session"""
        return self.session

    def apply_session_to_webdriver(self, driver: WebDriver):
        """将 API 登录的 session/cookie 应用到 Selenium WebDriver"""
        cookies = self.session.cookies

        # 首先访问一个页面，以确保可以设置 cookies
        driver.get(GLOBAL_VARS["ui_base_url"])

        for cookie in cookies:
            cookie = {
                "name": cookie.name,
                "value": cookie.value,
                "path": cookie.path
            }
            driver.add_cookie(cookie)

        # 刷新页面使 cookies 生效
        driver.refresh()

    def logout(self):
        """登出 API"""
        logout_url = f"{self.base_url}/logout"
        response = self.session.post(logout_url)
        if response.status_code == 200:
            logger.info("✅ 退出登录成功")
        else:
            logger.error(f"❌ 退出登录失败: {response.text}")

    def modify_password(self, driver: WebDriver, old, new):
        base_ui = BaseUI(driver)
        elem = base_ui.get_element((By.XPATH, "//div[@class='el-message-box']//p"), timeout=3, raise_exception=False)
        if elem:
            logger.info("正在修改密码...")
            base_ui.click((By.XPATH, "//button[./span[contains(text(), '确定')]]"))
            base_ui.input((By.XPATH, "//div[./label[@for='oldPassword']]/following-sibling::div//input"), old)
            base_ui.input((By.XPATH, "//div[./label[@for='newPassword']]/following-sibling::div//input"), new)
            base_ui.input((By.XPATH, "//div[./label[@for='checkPassword']]/following-sibling::div//input"), new)
            base_ui.click((By.XPATH, "//button[./span[contains(text(), '保存')]]"))
            res_text = base_ui.get_text((By.XPATH, "//div[@role='alert']//p"))
            if res_text == "密码修改成功,将在2秒后跳转到登录页面":
                logger.info("修改成功！")
                base_ui.sleep(2)
                return True

        return False

    def pass_modify_password(self, driver: WebDriver):
        base_ui = BaseUI(driver)
        elem = base_ui.get_element((By.XPATH, "//div[@class='el-message-box']//p"), timeout=3, raise_exception=False)
        if elem:
            base_ui.click((By.XPATH, "//button[./span[contains(text(), '确定')]]"))
            base_ui.sleep()
            base_ui.click((By.XPATH, "//button[./span[contains(text(), '取消')]]"))

# # 测试代码：
# if __name__ == "__main__":
#     auth = AuthManager("yzm", "yzmZeta123", "USER", "ZETATECH", "ZETATECH")
#     driver = GetDriver().get_driver()
#     auth.apply_session_to_webdriver(driver)
