#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/6/3
# @function: 采集端系统监控
# @version : V1
from selenium.webdriver.common.by import By
from ui_pages.iot_nav_page import NavigationBar


class Monitor(NavigationBar):

    def __init__(self, driver):
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._LEFT_MENU = "//ul[@role='menubar']//span[text()='{}']"
        self._REFRESH_BUTTON = (By.XPATH, "//button[@aria-disabled='false' and ./span[text()='刷新']]")

        super().__init__(driver)
        self.click_page_item("系统监控")
        self.click(self._REFRESH_BUTTON)

    def view_common_page(self, page_type):
        page_map = {
            "Overview": (
                (By.XPATH, "//iframe[contains(@src, 'zong-lan')]"),
                (By.XPATH, "//button[@title='Toggle SortBy']//div[text()='连接总超时']"),
                "overview"
            ),
            "Application Metrics": (
                (By.XPATH, "//iframe[contains(@src, 'application-metrics')]"),
                (By.XPATH, "//div[@aria-label='Load Average panel']//canvas[@class='flot-overlay']"),
                "app_metrics"
            ),
            "Cassandra": (
                (By.XPATH, "//iframe[contains(@src, 'cassandra')]"),
                (By.XPATH, "//section[@aria-label='连接总超时 panel']//div//span"),
                "cassandra"
            ),
            "Elasticsearch": (
                (By.XPATH, "//iframe[contains(@src, 'elasticsearch')]"),
                (By.XPATH, "//section[@aria-label='未分配的 shards panel']//div//span"),
                "elasticsearch"
            ),
            "FDC Server": (
                (By.XPATH, "//iframe[contains(@src, 'fdc-server')]"),
                (By.XPATH, "//div[@aria-label='$job：总存储及存储使用率 panel']//canvas[@class='flot-overlay']"),
                "fdc_server"
            ),
            "Kafka": (
                (By.XPATH, "//iframe[contains(@src, 'kafka')]"),
                (By.XPATH, "//section[@aria-label='当前队列消费堆积数量  (LAG) panel']//table"),
                "kafka"
            ),
            "MySQL": (
                (By.XPATH, "//iframe[contains(@src, 'mysql')]"),
                (By.XPATH, "//section[@aria-label='InnoDB 缓存池大小 panel']//div[contains(@class, 'panel-content')]//span"),
                "mysql"
            ),
            "Redis": (
                (By.XPATH, "//iframe[contains(@src, 'redis')]"),
                (By.XPATH, "//section[@aria-label='网路 I/O panel']//canvas"),
                "app_metrics"
            )
        }.get(page_type)

        self.click((By.XPATH, self._LEFT_MENU.format(page_type)))
        if self.switch_to_frame(page_map[0]) is not None:
            if self.get_element(page_map[1], timeout=30, poll_frequency=0.5, raise_exception=False):
                flag = True
                self.screenshot(f"case_data/images/output/monitor_{page_map[2]}.png")
            else:
                flag = False

            self.driver.switch_to.default_content()
        else:
            flag = False

        return flag
