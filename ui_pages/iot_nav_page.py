#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/3/3
# @function: 操作导航栏
# @version : V1
from selenium.webdriver.common.by import By
from ui_pages.base_ui import BaseUI


class NavigationBar(BaseUI):
    _LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
    _MENUITEM = "//ul[@class='el-menu el-menu--horizontal']//span[contains(text(), '{}')]"

    def click_page_item(self, item):
        elem_locator = self._MENUITEM.format(item)

        class_str = self.get_element_attribute((By.XPATH, elem_locator + "/parent::li"), "class")
        if "is-active" not in class_str:
            self.click((By.XPATH, elem_locator))
            self.wait_loading_done(self._LOADING_MASK)
