#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2024/11/11
# @function: webdriver管理
# @version : V1
import json
import os
import re
import subprocess
from typing import Optional
from loguru import logger
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService

_SUPPORTED_DRIVERS = ["chrome", "chrome-headless", "firefox", "firefox-headless", "edge"]

class GetDriver:
    def __init__(self, driver_name: str = 'chrome'):
        # 判断drivers_type是不是列表
        if isinstance(driver_name, str) and driver_name in _SUPPORTED_DRIVERS:
            self.driver_type = "headless" if "-" in driver_name else "head"
            self.driver_name = driver_name.split("-")[0].lower()
        else:
            logger.error(
                f"driver_name={driver_name}必须是str类型，且仅支持如下浏览器：{', '.join(_SUPPORTED_DRIVERS)}"
            )
            raise ValueError(f"driver_name必须是上述支持的字符串类型")

        self.is_ci = bool(os.environ.get('CI', False))

    @staticmethod
    def __check_dir_exist(dirname: Optional[str] = None) -> str:
        """
        检查计算机用户根目录中是否存在目录，不存在就创建，未指定则查询
        :param dirname: 目标目录
        :return: 缓存目录
        """
        user_dir = os.path.expanduser("~")
        if dirname is None:
            return user_dir
        cache_dir = os.path.join(user_dir, dirname)
        os.makedirs(cache_dir, exist_ok=True)
        return cache_dir

    def get_driver_path(self) -> str:
        """
        获取驱动路径，如果没有、版本与安装的浏览器版本不一致则自动更新下载，有的话获取缓存的驱动
        :return: 浏览器驱动路径
        """
        driver_config = {
            'chrome': {
                'query': r'reg query "HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon" /v version',
                'class': ChromeDriverManager,
                'name': 'chromedriver.exe'
            },
            'edge': {
                'query': r'reg query "HKEY_CURRENT_USER\Software\Microsoft\Edge\BLBeacon" /v version',
                'class': EdgeChromiumDriverManager,
                'name': 'msedgedriver.exe'
            },
            'firefox': {
                'query': r'reg query "HKEY_CURRENT_USER\SOFTWARE\Mozilla\Mozilla Firefox" /v CurrentVersion',
                'class': GeckoDriverManager,
                'name': 'geckodriver.exe'
            },
        }.get(self.driver_name)
        if not driver_config:
            raise ValueError(f'{self.driver_name} 驱动暂不支持')

        try:
            local_verinfo = subprocess.check_output(driver_config['query'], shell=True).decode()
            browser_verinfo = re.findall(r' ([0-9]+)\.[0-9]+', local_verinfo)
            if not browser_verinfo:
                logger.error(f'获取本地 {driver_config["name"].split(".")[0]} 浏览器版本失败：{local_verinfo}')
        except Exception as e:
            logger.error(f'查询本地浏览器版本失败: {e}')
            browser_verinfo = []

        drivers_path = os.path.join(self.__check_dir_exist(), '.wdm/drivers.json')
        ver_path = ''
        ver_path_key = ''
        driver_regex = re.compile(driver_config["name"].split(".")[0] + r'.*_for_([0-9]+)\.')
        if os.path.isfile(drivers_path):
            with open(drivers_path, 'r', encoding='utf-8') as file:
                try:
                    data = json.load(file)
                except Exception:
                    data = {}
            for k in data:
                cache_ver = driver_regex.findall(k)
                if cache_ver and browser_verinfo and cache_ver[0] == browser_verinfo[0]:
                    ver_path = data[k].get('binary_path', '')
                    ver_path_key = k

        if not ver_path:
            logger.info(f'未找到本地 {driver_config["name"].split(".")[0]} 驱动，开始下载，时间可能会比较长，请稍等......')
            ver_path = driver_config['class']().install()
            logger.info(f'驱动下载完成，驱动路径：{ver_path}')

        # 检查是不是正确的驱动路径，有的 google 驱动版本自动下载后路径是错误的，这里重新拼接一下
        if ver_path and not ver_path.endswith(driver_config['name']):
            logger.warning(f'不是正确的驱动路径，重新拼接地址。错误路径：{ver_path}')
            ver_path_new = os.path.realpath(os.path.join(os.path.dirname(ver_path), driver_config['name']))
            if os.path.isfile(drivers_path):
                with open(drivers_path, "r", encoding='utf-8') as f:
                    try:
                        data = json.load(f)
                    except Exception:
                        data = {}
                with open(drivers_path, "w", encoding='utf-8') as f:
                    for k in data:
                        cache_ver = driver_regex.findall(k)
                        if cache_ver and browser_verinfo and cache_ver[0] == browser_verinfo[0]:
                            ver_path_key = k
                    if ver_path_key:
                        data[ver_path_key]['binary_path'] = ver_path_new
                    json.dump(data, f, indent=4)
                if ver_path_key:
                    with open(drivers_path, 'r', encoding='utf-8') as f_new:
                        data_new = json.load(f_new)
                    ver_path = data_new.get(ver_path_key, {}).get('binary_path', ver_path_new)
            logger.info(f'驱动路径重新初始化成功：{ver_path}')

        if not ver_path:
            msg = (
                '谷歌驱动下载地址：https://googlechromelabs.github.io/chrome-for-testing/#stable\n'
                'edge驱动下载地址：https://msedgedriver.azureedge.net\n'
                '火狐驱动下载地址：https://github.com/mozilla/geckodriver/releases'
            )
            logger.error(msg)
            raise ValueError('驱动更新失败，请检查\n' + msg)
        return ver_path

    def get_driver(self):
        """
        获取浏览器驱动
        :return: 浏览器驱动
        """
        if self.is_ci:
            # 在 CI 环境中，使用无头模式
            if self.driver_name == "chrome":
                return self.chrome_headless_driver()
            elif self.driver_name == "firefox":
                return self.firefox_headless_driver()
            elif self.driver_name == "edge":
                return self.edge_headless_driver()
            else:
                logger.error(f"CI 环境暂不支持 {self.driver_name}")
                return None
        else:
            if self.driver_type == "head":
                if self.driver_name == "chrome":
                    return self.chrome_driver()
                elif self.driver_name == "firefox":
                    return self.firefox_driver()
                elif self.driver_name == "edge":
                    return self.edge_driver()
            elif self.driver_type == "headless":
                if self.driver_name == "chrome":
                    return self.chrome_headless_driver()
                elif self.driver_name == "firefox":
                    return self.firefox_headless_driver()
                elif self.driver_name == "edge":
                    return self.edge_driver()
            logger.error(f"暂不支持的驱动类型: {self.driver_type} - {self.driver_name}")
            return None

    def chrome_driver(self):
        """
        获取chrome驱动
        :return: chrome驱动
        """
        options = webdriver.ChromeOptions()
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_experimental_option('detach', True)
        options.add_argument("--force-device-scale-factor=1")
        options.add_argument("--high-dpi-support=1")
        # options.add_argument(f"--proxy-server={PROXY}")
        driver = webdriver.Chrome(service=ChromeService(self.get_driver_path()), options=options)
        driver.maximize_window()
        driver.delete_all_cookies()
        return driver

    def chrome_headless_driver(self):
        """
        获取无头chrome驱动
        :return: chrome驱动
        """
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        options.add_argument('--disable-gpu')
        options.add_argument("--no-sandbox")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--force-device-scale-factor=1")
        driver = webdriver.Chrome(service=ChromeService(self.get_driver_path()), options=options)
        driver.delete_all_cookies()
        return driver

    def firefox_driver(self):
        """
        获取firefox驱动
        :return: firefox驱动
        """
        driver = webdriver.Firefox(service=FirefoxService(self.get_driver_path()))
        driver.maximize_window()
        driver.delete_all_cookies()
        return driver

    def firefox_headless_driver(self):
        """
        获取无头firefox驱动
        :return: firefox驱动
        """
        options = webdriver.FirefoxOptions()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        driver = webdriver.Firefox(service=FirefoxService(self.get_driver_path()), options=options)
        driver.delete_all_cookies()
        return driver

    def edge_driver(self):
        """
        获取Edge驱动
        :return: Edge驱动
        """
        options = webdriver.EdgeOptions()
        options.use_chromium = True
        options.add_experimental_option('useAutomationExtension', False)
        options.add_experimental_option('excludeSwitches', ['enable-automation', 'enable-logging'])
        driver = webdriver.Edge(service=EdgeService(self.get_driver_path()), options=options)
        driver.maximize_window()
        driver.delete_all_cookies()
        return driver

    def edge_headless_driver(self):
        """
        获取无头Edge驱动
        :return: Edge 驱动
        """
        options = webdriver.EdgeOptions()
        options.use_chromium = True
        options.add_argument("--headless")
        options.add_argument('--disable-gpu')
        options.add_argument("--no-sandbox")
        options.add_argument("--window-size=1920,1080")
        options.add_experimental_option('useAutomationExtension', False)
        options.add_experimental_option('excludeSwitches', ['enable-automation', 'enable-logging'])
        driver = webdriver.Edge(service=EdgeService(self.get_driver_path()), options=options)
        driver.delete_all_cookies()
        return driver
