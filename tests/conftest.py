#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/2/19
# @function: 定义测试用例的钩子函数
# @version : V1
import re
import os
import time
from datetime import datetime
import pytest
import allure
from loguru import logger
from ui_pages.main_page import MainPage
from .common.auth import AuthManager
from api_clients.api_client import APIClient
from utils.get_driver import GetDriver
from utils.data_handle import data_handle
from config.global_vars import GLOBAL_VARS
from config.path_config import IMG_DIR, REPORT_DIR
from ui_pages.base_ui import BaseUI
from utils.files_handle import update_password_in_config
from utils.data_handle import FakerData
from config.settings import RunConfig


def login_client(username, password, account_type, tenantcode, sitecode=None, factorycode=None, driver=None):
    auth = AuthManager(username, password, account_type, tenantcode, sitecode, factorycode)
    if driver:
        auth.apply_session_to_webdriver(driver)
        time.sleep(3)
        auth.pass_modify_password(driver)
        # if auth.modify_password(driver, username, "yzmZeta123"):
        #     update_password_in_config("../FDC-automation-test/config/config.ini", "TEST", "PASSWORD", "yzmZeta123", False)
        #     auth = AuthManager(username, "yzmZeta123", account_type, tenantcode)
        #     auth.apply_session_to_webdriver(driver)
    session = auth.get_session()

    return session, driver

@pytest.fixture(scope="session")
def driver():
    """提供共享的 WebDriver 实例（整个测试会话中只创建一次）"""
    driver = None
    try:
        driver = GetDriver(RunConfig.driver_type).get_driver()  # 获取 WebDriver 实例
        yield driver
    finally:
        if driver:
            driver.quit()  # 测试结束后关闭 WebDriver

@pytest.fixture(scope="session")
def site_client():
    session, driver = login_client(username=GLOBAL_VARS["sitename"], password=GLOBAL_VARS["sitepassword"],
                                   account_type="ADMIN", tenantcode=GLOBAL_VARS["tenantcode"])
    return APIClient(session)

@pytest.fixture(scope="session")
def appplat_client():
    session, driver = login_client(username=GLOBAL_VARS["appplatname"], password=GLOBAL_VARS["appplatpassword"],
                                   account_type="ADMIN", tenantcode=GLOBAL_VARS["tenantcode"])
    return APIClient(session)

@pytest.fixture(scope="session")
def user_client(driver):
    assert driver is not None, "WebDriver 未正确初始化"
    session, update_driver = login_client(username=GLOBAL_VARS["username"], password=GLOBAL_VARS["password"],
                                          account_type="USER", tenantcode=GLOBAL_VARS["tenantcode"], sitecode=GLOBAL_VARS["sitecode"],
                                          factorycode=GLOBAL_VARS["factorycode"], driver=driver)
    return update_driver

@pytest.fixture(scope="session")
def page_opened():
    """用于跟踪是否已经打开了 IoT/APP 页面"""
    return {"iot_is_opened": False, "app_is_opened": False, "original_window": None}

@pytest.fixture(scope="session")
def open_page(user_client, page_opened):
    """
    页面打开控制器：返回一个懒执行函数
    """
    def _open(page_type):
        page_config = {
            "iot": {
                "status_key": "iot_is_opened",
                "opposite_key": "app_is_opened",
                "open_method": "open_iot"
            },
            "app": {
                "status_key": "app_is_opened",
                "opposite_key": "iot_is_opened",
                "open_method": "open_app"
            }
        }

        config = page_config.get(page_type)
        if config is None:
            logger.warning(f"未知页面类型: {page_type}")
            return user_client

        if not page_opened[config["status_key"]]:
            if page_opened["original_window"] is not None:
                user_client.switch_to.window(page_opened["original_window"])

            main_page = MainPage(user_client)
            open_method = getattr(main_page, config["open_method"])
            page_opened["original_window"] = open_method()
            page_opened[config["status_key"]] = True
            page_opened[config["opposite_key"]] = False

        return user_client  # 返回 driver 实例

    return _open


@pytest.fixture(scope="function", autouse=True)
def case_handle(request):
    """处理用例"""
    logger.trace("\n-----------------------------START-开始执行用例-----------------------------\n")

    # 仅在测试用例包含 `case` 参数时执行
    if "case" not in request.fixturenames:
        logger.warning("当前用例未定义 'case' 参数，跳过处理")
        return

    # 获取测试数据并进行预处理
    case = request.getfixturevalue("case")
    case = data_handle(obj=case, source=GLOBAL_VARS)

    # 更新测试用例的 case 数据，供后续钩子函数使用
    request.node.case = case

    logger.debug(f"当前执行的用例数据:{case}, {type(case)}")

    # 设置 Allure 用例标题
    allure.dynamic.title(case.get("title", "Unnamed Test"))

    # 检查是否需要跳过测试
    if not case.get("run", True):  # 默认 run=True，如果 False 则跳过
        reason = f"{case.get('title')}: 标记该用例为 false，不执行"
        logger.warning(reason)
        pytest.skip(reason)


def pytest_collection_modifyitems(items):
    for item in items:
        # 先检查是否使用了参数化
        if not hasattr(item, "callspec"):
            continue

        # 获取参数 `case`，确保它是字典
        parameters = item.callspec.params.get("case")
        if not isinstance(parameters, dict):
            continue

        # 获取 `severity`，如果不存在，则默认 NORMAL
        severity = parameters.get("severity", "").upper()
        severity_mapping = {
            "TRIVIAL": allure.severity_level.TRIVIAL,
            "MINOR": allure.severity_level.MINOR,
            "CRITICAL": allure.severity_level.CRITICAL,
            "BLOCKER": allure.severity_level.BLOCKER,
            "NORMAL": allure.severity_level.NORMAL,
        }
        severity_level = severity_mapping.get(severity, allure.severity_level.NORMAL)

        # 添加 Allure 严重级别标签
        item.add_marker(allure.severity(severity_level))
        logger.debug(f"为 {item.name} 添加严重级别： {severity_level}")

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """设置列"用例描述"的值为用例的标题title"""
    outcome = yield
    # 获取调用结果的测试报告，返回一个report对象
    # report对象的属性包括when（steup, call, teardown三个值）、nodeid(测试用例的名字)、outcome(用例的执行结果，passed,failed)
    report = outcome.get_result()
    # 将测试用例的title作为测试报告"用例描述"列的值。
    # 注意参数传递时需要这样写：@pytest.mark.parametrize("case", cases, ids=["{}".format(case["title"]) for case in cases])
    report.description = re.findall(r'\[(.*?)]', report.nodeid)[0] if '[' in report.nodeid else report.nodeid
    report.func = report.nodeid.split("[")[0]
    #  allure-pytest的报错截图添加到报告
    if report.when in ["call", "setup"] and report.failed:
        # 截图
        driver = item.funcargs.get("driver")
        if driver:
            logger.debug(f"{driver}： 开始进行截图操作......")
            # 创建不同浏览器驱动保存截图的目录
            driver_dir = os.path.join(IMG_DIR, str(driver).split(".")[2])
            os.makedirs(driver_dir, exist_ok=True)

            parameters = item.callspec.params.get("case", {})
            file_name = FakerData.remove_special_characters(
                target=parameters.get("title", "unknown_case")) + "_" + datetime.now().strftime(
                "%Y-%m-%d %H_%M_%S") + ".png"
            BaseUI(driver).screenshot(os.path.join(driver_dir, file_name))
        else:
            logger.warning("测试失败，但未找到 WebDriver，无法截图！")

def pytest_terminal_summary(terminalreporter, config):
    """
    收集测试结果
    """
    # 获取测试执行开始时间
    session_start_time = datetime.fromtimestamp(terminalreporter._sessionstarttime)
    _START_TIME = f"{session_start_time.year}年{session_start_time.month}月{session_start_time.day}日 " \
                  f"{session_start_time.hour}:{session_start_time.minute}:{session_start_time.second}"

    # 计算测试执行时间
    _DURATION = time.time() - terminalreporter._sessionstarttime

    # 统计 pytest 运行的各种状态
    _PASSED = len(terminalreporter.stats.get('passed', []))
    _ERROR = len(terminalreporter.stats.get('error', []))
    _FAILED = len(terminalreporter.stats.get('failed', []))
    _SKIPPED = len(terminalreporter.stats.get('skipped', []))
    _XPASSED = len(terminalreporter.stats.get('xpassed', []))
    _XFAILED = len(terminalreporter.stats.get('xfailed', []))
    _RERUN = len(terminalreporter.stats.get('rerun', []))

    # 获取 `--reruns` 选项值
    try:
        reruns_value = config.getoption("--reruns")
    except Exception:
        reruns_value = "未配置 --reruns 参数"

    # 计算测试用例总数
    _TOTAL = _PASSED + _FAILED + _ERROR + _SKIPPED + _XPASSED + _XFAILED

    # 计算成功率
    if(_TOTAL - _SKIPPED) > 0:
        _RATE = (_PASSED / (_TOTAL - _SKIPPED)) * 100
        test_result = f"- 用例成功率： {_RATE:.2f} %\n"
    else:
        _RATE = 0.00
        test_result = "- 用例成功率: 0.00 %\n"

    # 组织测试结果信息
    test_info = (
        f"各位同事, 大家好:\n"
        f"自动化用例于 {_START_TIME} 开始运行，运行时长：{_DURATION:.2f} s， 目前已执行完成。\n"
        f"--------------------------------------\n"
        f"#### 执行结果如下:\n"
        f"- 用例运行总数: {_TOTAL} 个\n"
        f"- 跳过用例个数（skipped）: {_SKIPPED} 个\n"
        f"- 实际执行用例总数: {_PASSED + _FAILED + _XPASSED + _XFAILED} 个\n"
        f"- 通过用例个数（passed）: {_PASSED} 个\n"
        f"- 失败用例个数（failed）: {_FAILED} 个\n"
        f"- 异常用例个数（error）: {_ERROR} 个\n"
        f"- 重新运行的用例数: {_RERUN}（reruns 配置: {reruns_value}）\n"
    )

    # 记录日志
    logger.success(f"\n{test_info}{test_result}")

    # 写入文件，方便流水线读取
    with open(os.path.join(REPORT_DIR, "test_result.txt"), "w", encoding="utf-8") as f:
        f.write(f"{test_info}{test_result}")
