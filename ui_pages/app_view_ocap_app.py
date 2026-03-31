#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/7/9
# @function: OCAP浏览
# @version : V1
from loguru import logger
from selenium.webdriver.common.by import By
from ui_pages.app_nav_page import NavigationBar
from utils.table_helper import TableHelper


class ViewOCAP(NavigationBar):

    def __init__(self, driver):
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._VUE_LOADING_MASK = (By.XPATH,
                                  "//div[contains(@class, 'vxe-loading') and contains(@class, 'vxe-table--loading')]")
        self._COMMON_BUTTON = "//button[./span[contains(., '{}')]]"
        self._ALERT_CONTENT = (By.XPATH, "//p[@class='el-message__content']")
        self._SELECT_LIST = "//ul[@class='el-scrollbar__view el-select-dropdown__list']//li[./span[.='{}']]"
        self._LISTBOX = "//div[@role='tooltip' and @aria-hidden='false']//div[@data-value='{}']"
        self._LISTBOX_SELECT_ALL = (By.XPATH, "//div[@role='tooltip' and @aria-hidden='false']/div[contains(., '全部')]")
        self._INPUT_QUERY_ITEM = "//div[./span[@class='mr10' and text()='{}：']]//input"

        self.context_list = []

        super().__init__(driver)
        self.click_page_item("OCAP 浏览")
        self.table_helper = TableHelper(self.driver)

    def query_data(self, query_info):
        """
        查询数据
        :param query_info: 查询条件
        """
        table_region = (By.XPATH, "//table//tbody//tr")
        page_size = (By.XPATH, "//div[@class='flex-justify-end mt10 el-pagination']//input[@placeholder='请选择']")

        self.click((By.XPATH, self._INPUT_QUERY_ITEM.format("机台类型")))
        self.click((By.XPATH, self._SELECT_LIST.format(query_info["机台类型"])))
        self.sleep()

        for key in ["机台号", "Chamber", "Recipe"]:
            if items := query_info.get(key):
                for value in items:
                    self.click((By.XPATH, self._INPUT_QUERY_ITEM.format(key)))
                    self.ctrl_click((By.XPATH, self._LISTBOX.format(value)))
                self.sleep()

        if value := query_info.get("Alarm Sensor"):
            self.input((By.XPATH, self._INPUT_QUERY_ITEM.format("Alarm Sensor")), value)

        self.click((By.XPATH, self._COMMON_BUTTON.format("查询")))
        self.wait_loading_done(self._VUE_LOADING_MASK, 2)

        if not self.get_elements(table_region):
            return

        # 页面切换显示50条/页
        self.click(page_size)
        self.click((By.XPATH, self._SELECT_LIST.format("50条/页")))

        self._get_context_list()

    def get_alarm_info(self, params_info: list, context_index):
        """
        获取参数Alarm信息
        :param params_info: 参数信息
        :param context_index: context索引
        :return: 报警等级、chart加载结果
        """
        summary_chart = "//div[contains(@class, 'summary-chart')]"
        alarm_trace_chart = "//div[contains(@class, 'alarm-trace-chart')]"
        alarm_realtime_chart = "//div[contains(@class, 'alarm-realtime-chart')]"
        details_row = "//div[@class='box']//tbody//tr"
        return_button = (By.XPATH, "//div[@class='flex-between']//span[text()='返回']")
        alarm_limit = []
        is_chart_precence = []

        table = self.get_element((By.XPATH, "//div[@class='vxe-table--body-wrapper body--wrapper']"))
        c_height = self.execute_js("return arguments[0].clientHeight", table)

        for param_info in params_info:
            target_xpath = (By.XPATH,
                          f"//tbody//tr[./td[1]//span[text()='{self.context_list[context_index]}'] and "
                          f"./td[10]//span[text()='{param_info['窗口'].split('>')[-1]}'] and "
                          f"td[11]//span[text()='{param_info['Alarm Indicator']}']]")    # 根据contextID、窗口、Alarm Indicator来定位目标行
            target_row = None

            while not target_row:
                target_row = self.get_element(target_xpath, timeout=5, raise_exception=False)
                if target_row:
                    distances = self.execute_js("""
                            const table = arguments[0].closest('table');
                            const container = table.parentElement;
                            const elementRect = arguments[0].getBoundingClientRect();
                            const containerRect = container.getBoundingClientRect();

                            return {
                                distance_to_top: elementRect.top - containerRect.top,
                                distance_to_bottom: containerRect.bottom - elementRect.bottom,
                                distance_to_left: elementRect.left - containerRect.left,
                                distance_to_right: containerRect.right - elementRect.right
                            };
                        """, target_row)

                    self.execute_js(f"arguments[0].scrollTop += {distances['distance_to_top']-10};", table)
                    target_row = self.get_element(target_xpath, timeout=5, raise_exception=False)
                    break
                else:
                    logger.info("滚动表格中....")
                    s_height = self.execute_js("return arguments[0].scrollHeight", table)
                    s_top = self.execute_js("return arguments[0].scrollTop", table)
                    self.execute_js(f"arguments[0].scrollTop += {c_height * 4.5 / 8};", table)

                    if s_top + c_height >= s_height:
                        break

            success_msg = f"contextid：[{self.context_list[context_index]}] 窗口：{param_info['窗口']} 参数：{param_info['Alarm Indicator']} 图表绘制成功。"
            fail_msg = f"contextid：[{self.context_list[context_index]}] 窗口：{param_info['窗口']} 参数：{param_info['Alarm Indicator']} 图表绘制失败。"

            if target_row:
                target_row.find_element(By.XPATH, "./td[17]//span").click()

                alarm_limit.append(self.get_text((By.XPATH, f"{details_row}//td[6]//span")))
                self.click((By.XPATH, f"{details_row}//td[3]"))
                if param_info['Alarm Indicator'].split("(")[0] not in ["ADSR", "Realtime", "RealtimeDuration"]:
                    elem1 = self.get_element((By.XPATH, f"{summary_chart}//canvas"), timeout=30,
                                             wait_type="visibility", raise_exception=False)
                    elem2 = self.get_element((By.XPATH, f"{alarm_trace_chart}//canvas"), timeout=30,
                                             wait_type="visibility", raise_exception=False)
                    if elem1 and elem2:
                        is_chart_precence.append(success_msg)
                    else:
                        is_chart_precence.append(fail_msg)
                else:
                    elem3 = self.get_element((By.XPATH, f"{alarm_realtime_chart}//canvas"), timeout=30,
                                             wait_type="visibility", raise_exception=False)
                    if elem3:
                        is_chart_precence.append(success_msg)
                    else:
                        is_chart_precence.append(fail_msg)
                # self.screenshot(f"case_data/images/output/{self.context_list[context_index]}_{param_info['Alarm Indicator']}.png")
                self.click(return_button)
            else:
                alarm_limit.append(None)
                logger.warning(f"OCAP浏览中未找到参数{param_info['窗口']}>{param_info['Alarm Indicator']}")

            self.execute_js("arguments[0].scrollTop = 0;", table)

        return alarm_limit, is_chart_precence

    def _get_context_list(self):
        """
        组装context列表，目前只支持提取第一页的，不涉及翻页后的内容，如果涉及到的context和参数过多，最多也只能支持100个参数（100条/页）
        :return: context去重后的列表
        """
        context_list = []
        context_column = (By.XPATH, "//tbody//tr//td[1]//span")
        table = self.get_element((By.XPATH, "//div[@class='vxe-table--body-wrapper body--wrapper']"))
        s_height = self.execute_js("return arguments[0].scrollHeight", table)
        s_top = self.execute_js("return arguments[0].scrollTop", table)
        c_height = self.execute_js("return arguments[0].clientHeight", table)

        while s_top + c_height < s_height:
            # 获取context列表
            context_list += self.get_all_elements_text(context_column)
            self.execute_js(f"arguments[0].scrollTop += {c_height};", table)
            s_height = self.execute_js("return arguments[0].scrollHeight", table)
            s_top = self.execute_js("return arguments[0].scrollTop", table)

        # 还原到列表顶部
        self.execute_js("arguments[0].scrollTop = 0;", table)

        # 去重
        unique_list = list(dict.fromkeys(context_list))
        self.context_list = sorted(unique_list, key=int, reverse=True)
