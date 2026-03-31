#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/6/6
# @function: 应用端主页
# @version : V1
from selenium.webdriver.common.by import By
from ui_pages.app_nav_page import NavigationBar

class APPMain(NavigationBar):

    def __init__(self, driver):
        self._ALERT_CONTENT = (By.XPATH, "//div[@role='alert']//p")
        
        super().__init__(driver)
        self.click_page_item("主页")

    def view_help_doc(self, doc_catalogue) -> str or bool:
        """
        查看帮助文档
        :return: str / bool
        """
        go_to_help = (By.XPATH, "//div[@class='help']")
        help_catalogue = "//div[@class='help']//div[@title='{}']"

        self.click(go_to_help)
        self.sleep(5)

        for item in doc_catalogue:
            self.click((By.XPATH, help_catalogue.format(item)))
            if self.get_text(self._ALERT_CONTENT, 5) == "未获取到对应资源地址！":
                return f"页面不存在：{item}"

        return True
