#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/6/6
# @function: 验证帮助文档的内容是否完整
# @version : V1
import allure
import pytest
from config.path_config import BASE_DIR
from tests.common.assert_helper import AssertHelper
from ui_pages.app_main_page import APPMain
from utils.files_handle import load_data_from_yaml, cope_yaml_data


asserttool = AssertHelper()
yaml_msg = load_data_from_yaml(rf"{BASE_DIR}\case_data\app_help_data.yaml")['test_cases_main_page']

class TestHelp:

    @allure.story(yaml_msg['view_doc_info']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "view_doc_info"))
    @pytest.mark.run(order=40)
    def test_view_help_doc(self, case, open_page):
        case_driver = open_page("app")
        appmain = APPMain(case_driver)
        res = appmain.view_help_doc(case["doc_catalogue"])

        with allure.step("断言 --> 验证帮助文档内容"):
            assert res, res
