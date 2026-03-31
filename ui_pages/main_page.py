#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/2/24
# @function: 主页面
# @version : V1
from selenium.webdriver.common.by import By
from ui_pages.base_ui import BaseUI


class MainPage(BaseUI):
    _IIOT_TEST = (By.XPATH, "//h2[text()='FDC-IIOT数据采集-BETA']")
    _APP_TEST = (By.XPATH, "FDC-IIOT数据采集-BETA")
    _MENUBAR = (By.XPATH, "//ul[@role='menubar']")

    def open_iot(self):
        original_window = self.driver.current_window_handle  # 记录当前窗口
        self.click(self._IIOT_TEST)
        self.switch_new_window()
        self.get_element(self._MENUBAR, timeout=30, wait_type="visibility")
        return original_window

    def open_app(self):
        original_window = self.driver.current_window_handle  # 记录当前窗口
        self.click(self._APP_TEST)
        self.switch_new_window()
        self.get_element(self._MENUBAR, timeout=30, wait_type="visibility")
        return original_window
