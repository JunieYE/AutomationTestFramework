#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/5/30
# @function: 采集端系统管理
# @version : V1
from selenium.webdriver.common.by import By
from ui_pages.iot_nav_page import NavigationBar
from config.global_vars import GLOBAL_VARS


class UserOperation(NavigationBar):

    def __init__(self, driver):
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._LISTBOX = "//div[@role='tooltip' and @aria-hidden='false']//ul[@role='listbox']"

        self._LEFT_MENU = "//ul[@role='menubar']//span[text()='{}']"

        self._NOTES_COL = (By.XPATH, "//div[@class='content border']//tbody//tr//td[2]//div")
        self._PAGE_SETUP = (By.XPATH, "//div[@class='el-select__selected-item el-select__placeholder']")
        self._PAGE_SETUP_LIST = self._LISTBOX + "//li//span[text()='{}条/页']"
        self._NEXT_PAGE_BUTTON = (By.XPATH, "//button[@aria-label='下一页']")

        super().__init__(driver)
        self.click_page_item("系统管理")

    def get_records(self) -> list:
        """
        获取用户操作记录
        :return: list
        """
        res_list = []
        self.click((By.XPATH, self._LEFT_MENU.format("用户操作记录")))
        self.wait_loading_done(self._LOADING_MASK)
        self.click(self._PAGE_SETUP)
        self.click((By.XPATH, self._PAGE_SETUP_LIST.format("50")))
        self.wait_loading_done(self._LOADING_MASK)

        page_count = len(GLOBAL_VARS["iot_operation_records"]) // 50
        record_remainder = len(GLOBAL_VARS["iot_operation_records"]) % 50
        if record_remainder != 0:
            page_count += 1

        res_list += self.get_all_elements_text(self._NOTES_COL)
        for i in range(1, page_count):
            self.click(self._NEXT_PAGE_BUTTON)
            self.wait_loading_done(self._LOADING_MASK)
            res_list += self.get_all_elements_text(self._NOTES_COL)

        return res_list
