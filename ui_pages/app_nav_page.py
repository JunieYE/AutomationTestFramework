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
    _MENUITEM = "//li[@role='menuitem' and ./span[contains(text(), '{}')]]"  # 主页、模型-Spec管理、OCAP 管理、OCAP 浏览、机台告警管理、分析算法
    _MENUOTHER = (By.XPATH, "//li[@role='menuitem']//i[@class='fa top-menu-other']")
    _TAB_CLOSE = "//div[@role='tablist']//div[./span[contains(text(), '{}')]]//span[@class='el-icon-close']"

    def click_page_item(self, item):
        elem_locator = (By.XPATH, self._MENUITEM.format(item))
        elem = self._wait_for_element(elem_locator)
        class_str = elem.get_attribute("class")
        if not class_str or "othermenu" in class_str:
            self.hover(self._MENUOTHER)
            self.sleep(2)
            class_str = elem.get_attribute("class")

        if "is-active" not in class_str:
            elem.click()
            self.wait_loading_done(self._LOADING_MASK)

    def close_page(self, item):
        self.click((By.XPATH, self._TAB_CLOSE.format(item)))
