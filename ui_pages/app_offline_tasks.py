#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/8/4
# @function: 离线任务
# @version : V1
from selenium.webdriver.common.by import By
from ui_pages.app_nav_page import NavigationBar
from utils.table_helper import TableHelper

class OffineTasks(NavigationBar):
    def __init__(self, driver):
        # 通用变量
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._VUE_LOADING_MASK = (By.XPATH,
                                  "//div[contains(@class, 'vxe-loading') and contains(@class, 'vxe-table--loading')]")
        self._COMMON_BUTTON = "//button[./span[contains(., '{}')]]"

        # 离线任务页面
        self._TAB_IMPORT = (By.XPATH, "//div[@id='tab-import']")

        super().__init__(driver)
        self.click_page_item("离线任务")
        self.table_helper = TableHelper(self.driver)

    def import_task_result(self, row=1):
        """
        获取导入任务的执行结果
        :param row: 第几行任务（默认第一行）
        :return: bool
        """
        self.click(self._TAB_IMPORT)
        self.click((By.XPATH, self._COMMON_BUTTON.format("刷新")))
        self.click((By.XPATH, f"(//span[contains(., '详情')])[{row}]"))
        self.sleep()
        ele_class = self.get_element_attribute((By.XPATH,"//div[@aria-label='导入结果']//div[@class='res-list']//i"),
                                               "class")
        res = "el-icon-check" in ele_class
        self.click((By.XPATH, "//div[@aria-label='导入结果']//button"))
        return res
