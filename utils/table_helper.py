#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/5/13
# @function: the script is used to do something.
# @version : V1
from selenium.webdriver.common.by import By
from loguru import logger
from selenium.webdriver.remote.webelement import WebElement
from ui_pages.base_ui import BaseUI


class TableHelper(BaseUI):

    def find_row_by_cell_text(self, location) -> WebElement or None:
        """
        根据某列中的文本查找对应行
        :param location: 元素定位（定位方式，定位表达式）
        :return: 包含该行的 WebElement 或 None
        """
        try:
            return self.get_element(location)
        except Exception as e:
            logger.error(f"无法找到包含该文本的行: {e}")
            return None

    def get_cell(self, row_elem: WebElement, column_index: int) -> WebElement or None:
        """
        从行元素中获取指定列的单元格
        :param row_elem: 行元素
        :param column_index: 列索引（从 1 开始）
        :return: 单元格元素
        """
        try:
            return row_elem.find_element(By.XPATH, f"./td[{column_index}]")
        except Exception as e:
            logger.error(f"无法获取第 {column_index} 列的单元格: {e}")
            return None

    def get_cell_from_table(self, location, target_col: int) -> WebElement or None:
        """
        直接从表格中根据文本和列索引获取目标单元格
        :param location: 元素定位（定位方式，定位表达式）
        :param target_col: 目标单元格所在列索引
        :return: 目标单元格 WebElement
        """
        row = self.find_row_by_cell_text(location)
        if row:
            return self.get_cell(row, target_col)
        logger.error(f"无法从表格中找到目标行或目标列 {target_col} 的单元格")
        return None
