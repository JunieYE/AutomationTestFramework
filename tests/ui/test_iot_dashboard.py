#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/5/30
# @function: 实时看板
# @version : V1
import allure
import pytest
from config.path_config import BASE_DIR
from tests.common.assert_helper import AssertHelper
from ui_pages.iot_dashboard_page import Dashboard
from utils.files_handle import load_data_from_yaml, cope_yaml_data


asserttool = AssertHelper()
yaml_msg = load_data_from_yaml(rf"{BASE_DIR}\case_data\iot_dashboard_data.yaml")['test_cases_dashboard']

class TestDashboard:

    @allure.story(yaml_msg['add_chart']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "add_chart"))
    @pytest.mark.run(order=26)
    def test_view_dashboard(self, case, open_page):
        case_driver = open_page("iot")

        with allure.step("添加看板图表"):
            dashboard = Dashboard(case_driver)
            dashboard.add_chart(case)
            res = dashboard.view_chart()

        with allure.step("断言 --> 看板有采集数据"):
            assert res is None, "实时看板没有采集数据，请排查原因！"
