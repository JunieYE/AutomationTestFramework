#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/5/28
# @function: 实时看板
# @version : V1
from selenium.webdriver.common.by import By
from ui_pages.iot_nav_page import NavigationBar


class Dashboard(NavigationBar):

    def __init__(self, driver):
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._LISTBOX = "//div[@role='tooltip' and @aria-hidden='false']//ul[@role='listbox']"
        
        super().__init__(driver)
        self.click_page_item("实时看板")

    def add_chart(self, chart_data):
        """
        实时看板添加图表
        :param chart_data: 图表数据
        """
        add_chart = (By.XPATH, "//div[@class='content border']//button[2]")  # 添加图表
        # 添加图表弹窗
        add_chart_window = "//div[@aria-label='添加图表']"
        input_chart_item = add_chart_window + "//input[./ancestor::div[./preceding-sibling::label[text()='{}']]]"  # 分区、类型、机台、规则、名称
        select_all_params = (By.XPATH, f"{add_chart_window}//span[@title='全选/取消']")
        submit_button = (By.XPATH, f"{add_chart_window}//button[.//span[text()='提交']]")  # 添加图表提交

        self.click(add_chart)
        input_map = ["分区", "类型", "机台", "规则"]
        for key in input_map:
            self.click((By.XPATH, input_chart_item.format(key + ":")))
            if key == "规则":
                self.click((By.XPATH, f"{self._LISTBOX}//li[text()=' {chart_data[key]}']"))
            else:
                self.click((By.XPATH, f"{self._LISTBOX}//span[text()='{chart_data[key]}']"))

        self.wait_loading_done(self._LOADING_MASK)
        self.click(select_all_params)

        self.input((By.XPATH, input_chart_item.format("名称")), chart_data["名称"])
        self.click(submit_button)

    def save_board(self):
        """
        保存看板
        """
        save_board = (By.XPATH, "//div[@class='content border']//button[3]")  # 保存看板
        # 保存看板弹窗
        input_board_name = (By.XPATH, "//div[@aria-label='保存']//input")
        ensure_button = (By.XPATH, "//div[@aria-label='保存']//button[./span[text()='确定']]")

        self.click(save_board)
        self.input(input_board_name, "myboard")
        self.click(ensure_button)

    def view_chart(self):
        """
        查看看板数据
        :return: 图表数据
        """
        self.sleep(10)
        chart_data = (By.XPATH, "//div[@style='position: absolute; inset: 60px 0px; text-align: center; line-height: 180px;']")
        elem = self.get_element(chart_data, raise_exception=False)
        if not elem:
            self.screenshot("case_data/images/output/dashboard.png")
        return elem
