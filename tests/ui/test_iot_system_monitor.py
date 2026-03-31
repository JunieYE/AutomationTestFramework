#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/6/4
# @function: 系统监控
# @version : V1
import allure
import pytest
from config.path_config import BASE_DIR
from tests.common.assert_helper import AssertHelper
from ui_pages.iot_system_monitor import Monitor
from utils.files_handle import load_data_from_yaml, cope_yaml_data


asserttool = AssertHelper()
yaml_msg = load_data_from_yaml(rf"{BASE_DIR}\case_data\iot_system_monitor.yaml")['test_cases_system_monitor']

class TestSystem:

    @allure.story(yaml_msg['view_monitor_page']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "view_monitor_page"))
    @pytest.mark.run(order=28)
    def test_view_records(self, case, open_page):
        case_driver = open_page("iot")

        with allure.step(f"进入{case['page']}页面"):
            system_monitor = Monitor(case_driver)
            res = system_monitor.view_common_page(case["page"])

        with allure.step(f"断言 --> {case['page']}服务正常使用"):
            assert res, f"{case['page']}服务不可用"
