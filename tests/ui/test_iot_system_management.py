#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/6/3
# @function: 采集层系统管理
# @version : V1
import allure
import pytest
from config.path_config import BASE_DIR
from tests.common.assert_helper import AssertHelper
from ui_pages.iot_system_config import UserOperation
from utils.files_handle import load_data_from_yaml, cope_yaml_data
from config.global_vars import GLOBAL_VARS


asserttool = AssertHelper()
yaml_msg = load_data_from_yaml(rf"{BASE_DIR}\case_data\iot_system_data.yaml")['test_cases_system_manage']

class TestSystem:

    @allure.story(yaml_msg['view_operation_records']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "view_operation_records"))
    @pytest.mark.run(order=27)
    def test_view_records(self, case, open_page):
        case_driver = open_page("iot")

        with allure.step("查看用户操作记录"):
            useroperation = UserOperation(case_driver)
            records = useroperation.get_records()

        with allure.step("断言 --> 用户操作记录与实际操作一致"):
            list_len = len(GLOBAL_VARS["iot_operation_records"])
            asserttool.assert_structure(GLOBAL_VARS["iot_operation_records"], records[:list_len][::-1])
