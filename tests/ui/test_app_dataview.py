#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/7/8
# @function: 数据浏览
# @version : V1
import allure
import pytest
from config.path_config import BASE_DIR
from tests.common.assert_helper import AssertHelper
from ui_pages.app_data_browse_page import DataBrowse
from utils.files_handle import load_data_from_yaml, cope_yaml_data


asserttool = AssertHelper()
yaml_msg = load_data_from_yaml(rf"{BASE_DIR}\case_data\app_dataview_data.yaml")['test_cases_dataview']

class TestDataView:

    @allure.story(yaml_msg['view_tracedata']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "view_tracedata"))
    @pytest.mark.run(order=48)
    def test_view_tracedata(self, case, open_page):
        case_driver = open_page("app")
        databrowse = DataBrowse(case_driver)
        databrowse.select_data(case)
        res = databrowse.view_trace_data(case["参数"])

        with allure.step("断言 --> 验证Trace数据浏览正常显示chart"):
            assert res, "图表没有正确加载！"

    @allure.story(yaml_msg['view_summarydata']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "view_summarydata"))
    @pytest.mark.run(order=49)
    def test_view_summarydata(self, case, open_page):
        case_driver = open_page("app")
        databrowse = DataBrowse(case_driver)
        databrowse.select_data(case)
        for params_info in case["参数信息"]:
            res = databrowse.view_summary_data(params_info)
            with allure.step("断言 --> 验证Summary数据浏览正常显示chart"):
                for index, r in enumerate(res):
                    assert r, f"{params_info['参数'][index]}参数的图表没有正确加载！"

    @allure.story(yaml_msg['view_realtimedata']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "view_realtimedata"))
    @pytest.mark.run(order=50)
    def test_view_realtimedata(self, case, open_page):
        case_driver = open_page("app")
        databrowse = DataBrowse(case_driver)
        res = databrowse.view_realtime_data(case)

        with allure.step("断言 --> 验证实时数据浏览正常采集数据"):
            assert res, "没有正在采集的数据！"
