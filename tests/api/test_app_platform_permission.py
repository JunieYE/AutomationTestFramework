#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/5/6
# @function: 测试应用管理功能权限是否完整
# @version : V1
import allure
import pytest
from config.path_config import BASE_DIR
from utils.files_handle import load_data_from_yaml, cope_yaml_data

yaml_msg = load_data_from_yaml(rf"{BASE_DIR}\case_data\permission_data.yaml")['test_cases_app_plat']

@pytest.mark.run(order=1, group="permission")
class TestAPPPlat:

    @allure.story(yaml_msg['apps_info']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "apps_info"))
    @pytest.mark.run(order=9)
    def test_apps_info(self, case, appplat_client):
        endpoint = case.get('endpoint')
        res = appplat_client.get(endpoint[0], params={"standard": True})['data']
        apps = case.get('assert_msg').get('apps')
        with allure.step("断言 --> 应用管理信息与预期一致"):
            for category in res:
                for app in category['apps']:
                    app_name = app['appName']
                    assert app_name in apps, f"应用的信息不在预期值中: 预期 {apps}, 实际 {app_name}"

        res = appplat_client.get(endpoint[1])['data']
        tenants = case.get('assert_msg').get('tenants')
        with allure.step("断言 --> 租户管理信息与预期一致"):
            for category in res:
                for tenant in category['tenants']:
                    tenant_name = tenant['tenantName']
                    assert tenant_name in tenants, f"租户的信息不在预期值中: 预期 {tenants}, 实际 {tenant_name}"
