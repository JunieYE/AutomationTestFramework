#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/7/2
# @function: 采集层数据浏览
# @version : V1
import time
from selenium.webdriver.common.by import By
from ui_pages.app_nav_page import NavigationBar
from utils.table_helper import TableHelper
from loguru import logger


class DataBrowse(NavigationBar):

    def __init__(self, driver):
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._SELECT_LIST = "//ul[@class='el-scrollbar__view el-select-dropdown__list']//li//span[.='{}']"
        self._VSM_LIST = "//div[@class='vsm--list']//div[contains(@class, '{}')]"
        self._COMMON_BUTTON = "//button[./span[contains(., '{}')]]"
        self._CHART_LOADING_MASK = (By.XPATH, "//div[@class='box h100']//div[contains(@class, 'el-loading-mask')]")
        self._CHART_REGION = (By.XPATH, "//div[contains(@class, 'chart-wrap')]")
        self._DATA_TABS_LIST = "//div[./span[@class='fdc-tabs-label' and contains(., '{}')]]"

        super().__init__(driver)
        self.click_page_item("数据浏览")
        self.table_helper = TableHelper(self.driver)

    def select_data(self, data_info):
        """
        选择数据
        :param data_info: 查询条件
        :return:
        """
        i = 1
        button_status = True
        data_type_list = ["机台类型", "机台号", "Chamber", "Recipe"]
        page_locator = (By.XPATH, self._VSM_LIST.format("历史数据浏览"))
        query_setting = "//div[./label[.='{}：']]//input"
        search = (By.XPATH, f"//div[@class='query-form box']{self._COMMON_BUTTON.format('查询')}")
        select_data = (By.XPATH, "//div[contains(@class, 'flex-between')]//span[contains(., '选择数据')]")
        reset = (By.XPATH, f"//div[contains(@class, 'flex-between')]{self._COMMON_BUTTON.format('重置')}")
        ensure = (By.XPATH, f"//div[contains(@class, 'flex-between')]{self._COMMON_BUTTON.format('确定')}")

        elem_class = self.get_element_attribute(page_locator, "class")
        if "vsm--item_open" not in elem_class:
            self.click(page_locator)

        self.sleep(3)
        if not self.get_element_attribute((By.XPATH, self._DATA_TABS_LIST.format("选择数据")), "aria-selected"):
            self.click((By.XPATH, self._DATA_TABS_LIST.format("选择数据")))

        self.click(reset)

        for key in data_type_list:
            if data_list := data_info.get(key):
                next_button = (By.XPATH, f"(//span[contains(@class, 'next-btn')])[{i}]")
                query_type = {
                    "机台类型": "equipment_type",
                    "机台号": "equipment_id",
                    "Chamber": "chamber_id",
                    "Recipe": "recipe_id",
                }.get(key)
                for value in data_list:
                    xpath = (By.XPATH, f"//div[@prop='{query_type}']//div[@data-value='{value}']")
                    elem = self.get_element(xpath)
                    self.execute_js("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});", elem)
                    self.ctrl_click(xpath)
                    self.click(next_button)
                i += 1

        if query_number := data_info.get("查询笔数"):
            self.input((By.XPATH, query_setting.format("查询笔数")), query_number)

        if data_type := data_info.get("数据类型"):
            self.click((By.XPATH, query_setting.format("数据类型")))
            self.click((By.XPATH, self._SELECT_LIST.format(data_type)))

        if dcqv := data_info.get("DCQV"):
            compare = dcqv.split(" ")[0]
            value = dcqv.split(" ")[1]
            self.click((By.XPATH, f"{query_setting.format('DCQV')}[@placeholder='请选择']"))
            self.click((By.XPATH, self._SELECT_LIST.format(compare)))
            self.input((By.XPATH, f"{query_setting.format('DCQV')}[@placeholder='请输入DCQV']"), value)

        if sample := data_info.get("采样"):
            value = sample.split(" ")[0]
            sample_type = sample.split(" ")[1]
            self.input((By.XPATH, f"{query_setting.format('采样')}[@placeholder='请输入采样']"), value)
            self.click((By.XPATH, f"{query_setting.format('采样')}[@placeholder='请选择']"))
            self.click((By.XPATH, self._SELECT_LIST.format(sample_type)))

        self.click(search)
        start_time = time.time()
        while button_status:
            button_status = self.get_element_attribute(search, "disabled")
        end_time = time.time()
        execution_time = end_time - start_time
        logger.info(f"代码执行时间: {execution_time:.6f} 秒")

        self.click(select_data)
        self.click(ensure)
        self.sleep(5)

    def view_trace_data(self, params):
        """
        查看trace data chart
        :param params: 参数列表
        :return: bool
        """
        self._switch_to_data_tab("Trace 数据浏览")
        self._select_params_by_value(params)
        return self.wait_for_chart_loading(self._CHART_REGION)

    def view_erdc_data(self, params):
        """
        查看erdc data chart
        :param params: 参数列表
        :return: bool
        """
        self._switch_to_data_tab("ERDC 数据浏览")
        self._select_params_by_value(params)
        return self.wait_for_chart_loading(self._CHART_REGION)

    def view_summary_data(self, param_info):
        """
        查看summary data chart
        :param param_info: 参数信息
        :return:
        """
        res = []
        select_model = f"//div[@class='box h100']//div[@role='treeitem' and .//div[@title='{param_info['模型']}']]"
        select_window = select_model + f"/div[@role='group']/div[@role='treeitem' and .//div[@title='{param_info['窗口']}']]"

        self._switch_to_data_tab("Summary 数据浏览")

        self._expand_if_needed((By.XPATH, select_model))
        self._expand_if_needed((By.XPATH, select_window))
        for param in param_info['参数']:
            select_param = select_window + f"/div[@role='group']/div[@role='treeitem' and .//div[@title='{param}']]"
            self.click((By.XPATH, select_param))
            self.wait_loading_done(self._CHART_LOADING_MASK, 5)
            res.append(self.wait_for_chart_loading(self._CHART_REGION))
        return res

    def view_realtime_data(self, data_info):
        """
        实时采集数据查看
        :param data_info: 查询条件
        :return: bool
        """
        i = 1
        data_type_list = ["机台类型", "机台号", "Chamber"]
        page_locator = (By.XPATH, self._VSM_LIST.format("实时数据浏览"))
        search = (By.XPATH, f"//div[@class='button-list']{self._COMMON_BUTTON.format('搜索')}")
        select_eqptype = f"//div[@role='treeitem' and .//div[@title='{data_info.get('机台类型')}']]"
        select_eqp = select_eqptype + f"/div[@role='group']/div[@role='treeitem' and .//div[@title='{data_info.get('机台号')}']]"
        select_chamber = select_eqp + f"/div[@role='group']/div[@role='treeitem' and .//div[@title='{data_info.get('Chamber')}']]"

        elem_class = self.get_element_attribute(page_locator, "class")
        if "vsm--item_open" not in elem_class:
            self.click(page_locator)

        for key in data_type_list:
            if value := data_info.get(key):
                next_button = (By.XPATH, f"(//span[contains(@class, 'next-btn')])[{i}]")
                query_type = {
                    "机台类型": "equipmentTypeName",
                    "机台号": "equipmentId",
                    "Chamber": "chamberId",
                }.get(key)
                xpath = (By.XPATH, f"//div[@prop='{query_type}']//div[@data-value='{value}']")
                elem = self.get_element(xpath)
                self.execute_js("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});", elem)
                self.click(xpath)
                if i <= 2:
                    self.click(next_button)
                i += 1
            else:
                break

        self.click(search)

        if chamber := data_info.get('Chamber'):
            chamber_cell = (By.XPATH, f"//div[@class='vxe-table--main-wrapper']//tbody//tr[./td[4]//span[text()='{chamber}']]")
            chamber_row = self.table_helper.find_row_by_cell_text(chamber_cell)
            check_cell = self.table_helper.get_cell(chamber_row, 1)
            contextid_cell = self.table_helper.get_cell(chamber_row, 5)
            if not contextid_cell.text:
                logger.error("所查询的chamber未检测到实时采集数据，请排查原因。")
                return False
            check_cell.find_element(By.XPATH, f"//span[contains(@class, 'vxe-cell--checkbox')]").click()

        self.click((By.XPATH, select_eqptype))
        self.click((By.XPATH, select_eqp))
        self.click((By.XPATH, select_chamber))
        for param in data_info.get('参数'):
            select_param = select_chamber + f"/div[@role='group']/div[@role='treeitem' and .//div[@title='{param}']]"
            self.click((By.XPATH, select_param))
            self.screenshot(f"case_data/images/output/realtime_{param}.png")
        return True

    def _expand_if_needed(self, locator):
        """展开树节点：如果 aria-expanded 不为 True 则点击展开"""
        if self.get_element_attribute(locator, "aria-expanded") != "true":
            self.click(locator)

    def _switch_to_data_tab(self, tab_name: str):
        """统一切换 Tab 页"""
        tab_xpath = (By.XPATH, self._DATA_TABS_LIST.format(tab_name))
        if self.get_element_attribute(tab_xpath, "aria-selected") != "true":
            self.click(tab_xpath)

    def _select_params_by_value(self, values: list):
        """根据参数值执行 ctrl+click 选择"""
        param_xpath_tpl = "//div[@class='fdc-select param-select']//div[@data-value='{}']"
        for val in values:
            self.ctrl_click((By.XPATH, param_xpath_tpl.format(val)))
