#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/7/25
# @function: 应用端系统管理
# @version : V1
from selenium.webdriver.common.by import By
from ui_pages.app_nav_page import NavigationBar
from config.global_vars import GLOBAL_VARS


class SystemConfig(NavigationBar):

    def __init__(self, driver):
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._VUE_LOADING_MASK = (By.XPATH,
                                  "//div[contains(@class, 'vxe-loading') and contains(@class, 'vxe-table--loading')]")
        self._LISTBOX = "//div[@role='tooltip' and @aria-hidden='false']//ul[@role='listbox']"
        self._SELECT_LIST = "//ul[@class='el-scrollbar__view el-select-dropdown__list']//li//span[.='{}']"
        self._COMMON_BUTTON = "//button[./span[contains(., '{}')]]"
        self._LEFT_MENU = "//div[@class='vsm--list']//div[@class='vsm--item {}']"
        self._QUERY_ITEM = "//input[@placeholder='{}']"

        super().__init__(driver)
        self.click_page_item("系统管理")

    def get_records(self) -> list:
        """
        获取用户操作记录
        :return: list
        """
        notes_col = "//tbody//tr[./td//div[text()='{}']]//td[6]//span"
        res_list = []

        self.click((By.XPATH, self._LEFT_MENU.format("操作记录")))
        self.wait_loading_done(self._VUE_LOADING_MASK, timeout=5)
        self.click((By.XPATH, self._QUERY_ITEM.format("请选择操作用户")))
        self.click((By.XPATH, self._SELECT_LIST.format(f"{GLOBAL_VARS['username']}（{GLOBAL_VARS['username']}）")))
        self.click((By.XPATH, self._COMMON_BUTTON.format("搜索")))
        self.wait_loading_done(self._VUE_LOADING_MASK, timeout=5)

        table = self.get_element((By.XPATH, "//div[@class='vxe-table--body-wrapper body--wrapper']"))
        c_height = self.execute_js("return arguments[0].clientHeight", table)
        for i in range(len(GLOBAL_VARS["app_operation_records"])):
            col_text = self.get_text((By.XPATH, notes_col.format(str(i+1))))
            if col_text is None:
                self.execute_js(f"arguments[0].scrollTop += {c_height};", table)
                col_text = self.get_text((By.XPATH, notes_col.format(str(i+1))))

            res_list.append(col_text)

        return res_list
