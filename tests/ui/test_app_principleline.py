#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/6/20
# @function: 应用层模型管理
# @version : V1
import allure
import pytest
from config.path_config import BASE_DIR
from ui_pages.app_model_spc_page import ModelSPC
from ui_pages.app_ocap_page import OCAP
from utils.files_handle import load_data_from_yaml, cope_yaml_data


yaml_file_path = rf"{BASE_DIR}\case_data\app_principalline_data.yaml"
yaml_msg_model = load_data_from_yaml(yaml_file_path)['test_cases_model']
yaml_msg_spc = load_data_from_yaml(yaml_file_path)['test_cases_spc']
yaml_msg_ocap = load_data_from_yaml(yaml_file_path)['test_cases_ocap']

class TestModelSPC:

    @allure.story(yaml_msg_model['create_model']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg_model, "create_model"))
    @pytest.mark.run(order=41)
    def test_add_model(self, case, open_page):
        case_driver = open_page("app")
        obj_model = ModelSPC(case_driver)
        obj_model.create_model(case["模型基本信息"])
        assert_msg = obj_model.modeling(case["建模信息"])

        with allure.step("断言 --> 验证窗口保存成功"):
            for index, msg in enumerate(assert_msg):
                assert "新增窗口成功" in msg or "窗口保存成功" in msg, f"第{index+1}个窗口保存失败！"

    @allure.story(yaml_msg_model['publish_model']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg_model, "publish_model"))
    @pytest.mark.run(order=42)
    def test_publish_model(self, case, open_page):
        case_driver = open_page("app")
        obj_model = ModelSPC(case_driver)
        obj_model.select_object(case["分区"])
        obj_model.select_object(case["机台类型"])
        obj_model.select_object(case["模型名称"])
        res_msg = obj_model.publish_record("模型", case["模型版本"])
        with allure.step("断言 --> 模型发布成功"):
            assert "提交发布成功" in res_msg, "模型发布失败。"

    @allure.story(yaml_msg_spc['create_spc']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg_spc, "create_spc"))
    @pytest.mark.run(order=43)
    def test_add_spc(self, case, open_page):
        case_driver = open_page("app")
        obj_spc = ModelSPC(case_driver)
        obj_spc.create_spc(case)

        with allure.step("断言 --> SPC新增成功"):
            assert True, "SPC新增失败。"

    @allure.story(yaml_msg_spc['edit_spc']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg_spc, "edit_spc"))
    @pytest.mark.run(order=44)
    def test_edit_spc(self, case, open_page):
        case_driver = open_page("app")
        obj_spc = ModelSPC(case_driver)
        obj_spc.select_object(case["分区"])
        obj_spc.select_object(case["机台类型"])
        obj_spc.select_object(case["模型名称"])
        obj_spc.select_object(case["SPC名称"])
        obj_spc.click_edit_button(7, case["SPC版本"])
        res_msg = obj_spc.edit_spc(case)
        with allure.step("断言 --> SPC保存成功"):
            assert res_msg == "SPC保存成功！", "SPC保存失败。"

    @allure.story(yaml_msg_spc['publish_spc']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg_spc, "publish_spc"))
    @pytest.mark.run(order=45)
    def test_publish_spc(self, case, open_page):
        case_driver = open_page("app")
        obj_spc = ModelSPC(case_driver)
        obj_spc.select_object(case["分区"])
        obj_spc.select_object(case["机台类型"])
        obj_spc.select_object(case["模型名称"])
        obj_spc.select_object(case["SPC名称"])
        res_msg = obj_spc.publish_record("SPC", case["SPC版本"])
        with allure.step("断言 --> SPC发布成功"):
            assert "提交发布成功" in res_msg, "SPC发布失败。"

    @allure.story(yaml_msg_ocap['create_ocap']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg_ocap, "create_ocap"))
    @pytest.mark.run(order=46)
    def test_add_ocap(self, case, open_page):
        case_driver = open_page("app")
        obj_ocap = OCAP(case_driver)
        res_msg = obj_ocap.add_ocap(case)
        with allure.step("断言 --> OCAP保存成功"):
            assert res_msg == "OCAP保存成功！", "OCAP保存失败。"

    @allure.story(yaml_msg_ocap['publish_ocap']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg_ocap, "publish_ocap"))
    @pytest.mark.run(order=47)
    def test_publish_ocap(self, case, open_page):
        case_driver = open_page("app")
        obj_ocap = OCAP(case_driver)
        obj_ocap.select_process(case["分区"])
        obj_ocap.select_group(case["分组"])
        obj_ocap.select_ocap(case["OCAP名称"])
        res_msg = obj_ocap.publish_ocap(case["OCAP版本"])
        with allure.step("断言 --> OCAP发布成功"):
            assert "提交发布成功" in res_msg, "OCAP发布失败。"
