#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/4/18
# @function: 测试SF平台的相关权限.
# @version : V1
import allure
import pytest
from loguru import logger
from config.path_config import BASE_DIR
from tests.common.assert_helper import AssertHelper
from utils.data_handle import get_dept_ids, get_dept_id
from utils.files_handle import load_data_from_yaml, cope_yaml_data

asserttool = AssertHelper()
yaml_msg = load_data_from_yaml(rf"{BASE_DIR}\case_data\permission_data.yaml")['test_cases_sf']

class TestSF:

    @allure.story(yaml_msg['site_msg']['allure_story'])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "site_msg"))
    @pytest.mark.run(order=1)
    def test_site_message(self, case, site_client):
        res = site_client.get(case.get('endpoint'))
        del res['data']['id']
        with allure.step("断言 --> site信息与预期一致"):
            asserttool.assert_structure(case.get('assert_msg'), res['data'])

    @allure.story(yaml_msg['license_tenant']["allure_story"])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "license_tenant"))
    @pytest.mark.run(order=2)
    def test_license_tenant(self, case, site_client):
        res = site_client.get(case.get('endpoint'))
        with allure.step("断言 --> license信息与预期一致"):
            asserttool.assert_structure(case.get('assert_msg'), res['data'])

    @allure.story(yaml_msg['license_tenant_app']["allure_story"])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "license_tenant_app"))
    @pytest.mark.run(order=3)
    def test_license_tenant_app(self, case, site_client):
        res = site_client.get(case.get('endpoint'))
        with allure.step("断言 --> license信息与预期一致"):
            asserttool.assert_structure(case.get('assert_msg'), res['data'])

    @allure.story(yaml_msg['license_tenant_module']["allure_story"])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "license_tenant_module"))
    @pytest.mark.run(order=4)
    def test_license_tenant_module(self, case, site_client):
        res = site_client.get(case.get('endpoint'))
        with allure.step("断言 --> license信息与预期一致"):
            asserttool.assert_structure(case.get('assert_msg'), res['data'])

    @allure.story(yaml_msg['apps_subscription']["allure_story"])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "apps_subscription"))
    @pytest.mark.run(order=6)
    def test_apps_subscription(self, case, site_client):
        res = site_client.get(case.get('endpoint'))
        with allure.step("断言 --> license信息与预期一致"):
            asserttool.assert_structure(case.get('assert_msg'), res['data'])

    @allure.story(yaml_msg['apps_authorize']["allure_story"])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "apps_authorize"))
    @pytest.mark.run(order=7)
    def test_apps_authorize(self, case, site_client):
        res = site_client.get(case.get('endpoint'))
        with allure.step("断言 --> license信息与预期一致"):
            asserttool.assert_structure(case.get('assert_msg'), res['data'])

    @allure.story(yaml_msg['add_depts']["allure_story"])
    @pytest.mark.parametrize("case", cope_yaml_data(yaml_msg, "add_depts"))
    @pytest.mark.run(order=8)
    def test_add_depts(self, case, site_client):
        endpoint = case.get('endpoint')
        dept_tree = site_client.get(f"{endpoint[0]}/tree")['data']
        existing_ids = get_dept_ids(dept_tree)

        def create_dept_path(path):
            current_dept = get_dept_id(path, existing_ids)
            parent_uid = ""
            parent_path = None
            flag = False
            i = 0

            if not current_dept:
                # 全路径不存在，从头创建
                for name in path.split('/'):
                    dept_payload = {
                        "siteCode": case['req_msg']['sitecode'],
                        "deptName": name,
                        "parentDeptUid": parent_uid,
                        "deptPath": parent_path,
                        "fab": False
                    }
                    response = site_client.post(endpoint[0], json=dept_payload)
                    parent_uid = response['data']['deptUid']
                    parent_path = response['data']['deptPath']
                    flag = response['success']
                    existing_ids[parent_path] = parent_uid
            else:
                # 存在部分路径，补齐缺失部分
                parent_uid = current_dept['deptUid']
                parent_path = current_dept['deptPath']
                remaining = path[len(parent_path):].strip('/')
                for name in remaining.split('/'):
                    if not name:
                        continue
                    dept_payload = {
                        "siteCode": case['req_msg']['sitecode'],
                        "deptName": name,
                        "parentDeptUid": parent_uid,
                        "deptPath": parent_path,
                        "fab": False
                    }
                    response = site_client.post(endpoint[0], json=dept_payload)
                    parent_uid = response['data']['deptUid']
                    parent_path = response['data']['deptPath']
                    flag = response['success']
                    existing_ids[parent_path] = parent_uid
                    i += 1

            if i == 0:
                return "部门已存在，跳过创建"
            else:
                return flag

        for dept_path in case['req_msg']['deptnames']:
            r = create_dept_path(dept_path)
            if isinstance(r, bool):
                with allure.step("断言 --> 部门创建成功"):
                    assert r, f"部门 {dept_path} 创建失败。"
            else:
                logger.info(r)

        payload = {
            "total": 0,
            "pageNumber": 1,
            "pageSize": 100
        }
        existing_user_list = site_client.get(endpoint[2], params=payload)['data']['dataList']

        for user_path, user_infos in case['req_msg']['users'].items():
            dept_uid = existing_ids[user_path]
            dept_name = user_path.rsplit("/", 1)[1]
            dept_path = user_path.rsplit("/", 1)[0]

            for user_info in user_infos:
                for user in existing_user_list:
                    if user_info["jobnumber"] == user["jobNumber"]:
                        move_in_payload = {
                            "depts": [],
                            "users": [
                                {
                                    "jobNumber": user_info["jobnumber"],
                                    "label": user_info["jobnumber"],
                                    "toBeDeleted": False
                                }
                            ]
                        }
                        r = site_client.post(endpoint[3].format(dept_uid), json=move_in_payload)
                        with allure.step("断言 --> 用户添加成功"):
                            assert r['success'], f"用户 {user_info['realname']} 添加到部门 {user_path}失败。"
                        return

                role_list = site_client.get(endpoint[4], params={"includeRole": True})['data']
                roleid_list = []
                case_role = user_info.get("role", [])
                for role in case_role:
                    for roleid_info in role_list:
                        if roleid_info["label"] == role:
                            roleid_list.append(roleid_info["id"])
                user_payload = {
                    "roles": case_role,
                    "depts": [{
                        "deptUid": dept_uid,
                        "deptName": dept_name,
                        "deptPath": dept_path,
                        "show": False,
                        "primary": True
                    }],
                    "positions": [],
                    "gender": user_info.get("gender"),
                    "preferLocale": "zh-CN",
                    "deptRoles": [],
                    "userPhoto": "",
                    "userExpireTime": None,
                    "jobScheduler": False,
                    "logViewer": False,
                    "alarmViewer": False,
                    "alarmConfig": False,
                    "isUserTimeValidityFlag": True,
                    "sites": [case['req_msg']['sitecode']],
                    "wxwork_id": "",
                    "realname": user_info["realname"],
                    "jobNumber": user_info["jobnumber"],
                    "tenantCode": case['req_msg']['tenantcode'],
                    "siteCode": case['req_msg']['sitecode'],
                    "extSpecs": {
                        "wxwork_id": ""
                    },
                    "email": user_info.get("email", None),
                    "roleUids": roleid_list
                }
                r = site_client.post(endpoint[1], json=user_payload)
                with allure.step("断言 --> 用户创建成功"):
                    assert r['success'], f"用户 {user_info['realname']} 创建失败。错误信息：{r['msg']}"
