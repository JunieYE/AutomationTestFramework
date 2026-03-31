#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/3/5
# @function: 采集层机台管理
# @version : V1
import allure
import pytest
from config.path_config import BASE_DIR
from tests.common.assert_helper import AssertHelper
from ui_pages.iot_overview_page import Overview, Sidebar, Equipment
from utils.files_handle import load_data_from_yaml, cope_yaml_data


asserttool = AssertHelper()
yaml_msg = load_data_from_yaml(rf"{BASE_DIR}\case_data\iot_eqp_data.yaml")['test_cases_overview']

class TestEQP:

    @allure.story(yaml_msg['add_eqp']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "add_eqp"))
    @pytest.mark.run(order=20)
    def test_add_eqp(self, case, open_page):
        case_driver = open_page("iot")
        sidebar = Sidebar(case_driver)
        existing_processes =sidebar.get_process_list()

        if case["process"] not in existing_processes:
            with allure.step(f"新增分区：{case['process']}"):
                sidebar.add_process(case["process"])
        sidebar.select_process(case["process"])

        existing_eqp_types = sidebar.get_eqp_type_list()
        if case["equipmenttype"] not in existing_eqp_types:
            with allure.step(f"新增机台类型：{case['equipmenttype']}"):
                sidebar.add_type(case["equipmenttype"])
            sidebar.select_process(case["process"])

        sidebar.select_eqp_type(case["equipmenttype"])

        eqp_name = case["eqpinfo"]["机台号"]
        existing_eqps = sidebar.get_eqp_list()
        if eqp_name not in existing_eqps:
            with allure.step(f"新增机台：{eqp_name}"):
                res = sidebar.add_eqp(case["eqpinfo"])

            with allure.step("断言 --> 机台新增成功"):
                assert res == "新增成功", f"❌ 机台新增失败，未查询到机台：{eqp_name}"

    @allure.story(yaml_msg['edit_eqp']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "edit_eqp"))
    @pytest.mark.run(order=21)
    def test_edit_eqp(self, case, open_page):
        case_driver = open_page("iot")
        sidebar = Sidebar(case_driver)
        sidebar.search_eqp(case["机台号"])
        sidebar.select_eqp(case["机台号"])

        eqp = Equipment(case_driver)
        for port_data in case["端口信息"]:
            with allure.step("新增端口"):
                res = eqp.add_port(port_data)

            with allure.step("断言 --> 端口编辑成功"):
                assert res, "端口编辑失败"

        if module_data := case.get("MODULE信息"):
            with allure.step("添加MODULE信息"):
                eqp.add_module(module_data)

        if params := case.get("PARAMS信息"):
            listname = params.get("listname")
            filepath = params.get("filepath")
            if listname and filepath:
                with allure.step("添加机台参数"):
                    eqp.import_params(listname, rf"{BASE_DIR}\{filepath}")

        if set_options := case.get("机台采集设置"):
            with allure.step("机台采集设置"):
                eqp.eqp_collect_settings(set_options)

    @allure.story(yaml_msg['eqp_rule_manage']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "eqp_rule_manage"))
    @pytest.mark.run(order=22)
    def test_eqp_rule_manage(self, case, open_page):
        case_driver = open_page("iot")
        sidebar = Sidebar(case_driver)
        sidebar.search_eqp(case["机台号"])
        sidebar.select_eqp(case["机台号"])

        eqp = Equipment(case_driver)

        with allure.step("添加规则"):
            res = eqp.add_rule(case)

        with allure.step("断言 --> 规则添加成功"):
            assert res == "新增成功", "规则添加失败"

        eqp.select_rule(case["采集名称"])

        if res and case.get("事件信息"):

            for event_data in case.get("事件信息"):
                with allure.step("添加规则事件"):
                    res = eqp.add_auto_event(event_data)

                with allure.step("断言 --> 事件添加成功"):
                    assert res == "新增成功", "事件添加失败"

                if res and event_data.get("元素"):
                    with allure.step("编辑事件元素"):
                        eqp.add_event_elements(event_data["名称"], event_data.get("元素"))

        if attr := case.get("属性设置"):
            with allure.step("设置PERMANENT规则属性"):
                res = eqp.set_perm_attribute(attr)

            with allure.step("断言 --> 属性设置成功"):
                assert res == "新增成功", "属性设置失败"

            if content := attr.get("脚本"):
                with allure.step("设置属性脚本"):
                    eqp.edit_perm_script(content)

        if collect_freq := case.get("参数采集频率"):
            with allure.step("设置规则采集参数"):
                eqp.rule_params_manage(collect_freq)

    @allure.story(yaml_msg['performance_testing']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "performance_testing"))
    @pytest.mark.run(order=23)
    def test_performance_testing(self, case, open_page):
        case_driver = open_page("iot")
        sidebar = Sidebar(case_driver)
        sidebar.search_eqp(case["机台号"])
        sidebar.select_eqp(case["机台号"])
        eqp = Equipment(case_driver)
        eqp.switch_navlist("概况")

        with allure.step("机台上线"):
            eqp.switch_eqp_status("上线")

        with allure.step("机台性能测试"):
            res = eqp.performance_testing(case["性能测试参数"])

        with allure.step("断言 --> 性能测试结果"):
            assert res, "性能测试失败"

    @allure.story(yaml_msg['eqp_reule_start']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "eqp_reule_start"))
    @pytest.mark.run(order=24)
    def test_rule_switch_status(self, case, open_page):
        case_driver = open_page("iot")
        sidebar = Sidebar(case_driver)
        sidebar.search_eqp(case["机台号"])
        sidebar.select_eqp(case["机台号"])
        eqp = Equipment(case_driver)
        eqp.switch_navlist("概况")

        with allure.step("机台上线"):
            eqp.switch_eqp_status("上线")

        for rule in case["规则名"]:
            with allure.step(f"规则{case['规则名']}启动"):
                res = eqp.switch_rule_status(rule, "启动")

            with allure.step(f"断言 --> 规则启动成功"):
                assert res == "启动成功", (
                    f"UI 文本错误: 设备 `{case['机台号']}` 规则 `{case['rule_name']}` "
                    f"期望 `启动成功`，实际 `{res}`")

    @allure.story(yaml_msg['import_eqp']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "import_eqp"))
    @pytest.mark.run(order=25)
    def test_import_eqp(self, case, open_page):
        case_driver = open_page("iot")
        overview = Overview(case_driver)
        overview.refresh_tree()
        overview.import_eqp(rf"{BASE_DIR}\{case['机台文件']}")
