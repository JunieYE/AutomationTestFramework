#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/7/14
# @function: 场景测试用例
# @version : V1
import allure
import pytest
from loguru import logger
from config.path_config import BASE_DIR
from ui_pages.app_model_spc_page import ModelSPC
from ui_pages.app_ocap_page import OCAP
from ui_pages.app_view_ocap_app import ViewOCAP
from utils.kafka_tools import Kafka
from utils.files_handle import load_data_from_yaml, cope_yaml_data


yaml_file_path = rf"{BASE_DIR}\case_data\app_scene_data.yaml"
yaml_msg = load_data_from_yaml(yaml_file_path)['test_cases_scene']

class TestSceneCase:

    @allure.story(yaml_msg['import_model']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "import_model"))
    @pytest.mark.run(order=70)
    def test_import_model(self, case, open_page):
        case_driver = open_page("app")

        with allure.step("模型管理"):
            modelspc = ModelSPC(case_driver)
            model_import_res = modelspc.import_model_spc(rf"{BASE_DIR}\{case['model_path']}", "模型")
            with allure.step("断言 --> 模型导入成功"):
                assert model_import_res, "模型导入失败。"
            modelspc.select_object(case["分区"])
            modelspc.select_object(case["机台类型"])
            modelspc.select_object(case["模型名称"])
            publish_res = modelspc.publish_record("模型", case["模型版本"])
            with allure.step("断言 --> 模型发布成功"):
                assert "提交发布成功" in publish_res, "模型发布失败。"

        modelspc.close_page("模型-Spec管理")

    @allure.story(yaml_msg['import_spc']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "import_spc"))
    @pytest.mark.run(order=71)
    def test_import_spc(self, case, open_page):
        case_driver = open_page("app")

        with allure.step("SPC管理"):
            modelspc = ModelSPC(case_driver)
            spc_import_res = modelspc.import_model_spc(rf"{BASE_DIR}\{case['spc_path']}", "SPC")
            with allure.step("断言 --> SPC导入成功"):
                assert spc_import_res, "SPC导入失败。"
            modelspc.select_object(case["分区"])
            modelspc.select_object(case["机台类型"])
            modelspc.select_object(case["模型名称"])
            modelspc.select_object(case["SPC名称"])
            publish_res = modelspc.publish_record("SPC", case["SPC版本"])
            with allure.step("断言 --> SPC发布成功"):
                assert "提交发布成功" in publish_res, "SPC发布失败。"

        modelspc.close_page("模型-Spec管理")

    @allure.story(yaml_msg['import_ocap']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "import_ocap"))
    @pytest.mark.run(order=72)
    def test_import_ocap(self, case, open_page):
        case_driver = open_page("app")

        with allure.step("OCAP管理"):
            ocap = OCAP(case_driver)
            ocap.add_group(case)
            ocap_import_res = ocap.import_ocap(rf"{BASE_DIR}\{case['ocap_path']}")
            with allure.step("断言 --> OCAP导入成功"):
                assert ocap_import_res, "OCAP导入失败。"
            ocap.select_process(case["分区"])
            ocap.select_group(case["分组"])
            ocap.select_ocap(case["OCAP名称"])
            publish_res = ocap.publish_ocap(case["OCAP版本"])
            with allure.step("断言 --> OCAP发布成功"):
                assert "提交发布成功" in publish_res, "OCAP发布失败。"

    @allure.story(yaml_msg['limit_confirm']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "limit_confirm"))
    @pytest.mark.run(order=73)
    def test_limit_confirm(self, case, open_page):
        case_driver = open_page("app")

        with allure.step("kafka生产数据"):
            kafka = Kafka(case["kafka_topic"])
            kafka.kafka_run(message_dir=rf"{case['kafka文件']}", key=case["message_key"])

        with allure.step("查看报警数据与图表"):
            view_ocap = ViewOCAP(case_driver)
            view_ocap.query_data(case["查询数据"])
            with allure.step("断言 --> 报警信息查询成功"):
                assert view_ocap.context_list, "报警信息为空！"

            for index, param_info in enumerate(case["参数信息"]):
                logger.info(f"index值：{index}")
                logger.info(f"param_info信息：{param_info}")
                alarm_list, chart_list = view_ocap.get_alarm_info(param_info, index)
                for expected, actual in zip(param_info, alarm_list):
                    with allure.step("断言 --> 参数报警等级与预期一致"):
                        assert expected["Alarm Type"] == actual, f"{expected['Alarm Indicator']} 报警等级与预期不一致，预期： {expected['Alarm Type']} ，实际： {actual}"

                for chart in chart_list:
                    with allure.step("断言 --> 参数图表绘制成功"):
                        assert "图表绘制失败" not in chart, chart
