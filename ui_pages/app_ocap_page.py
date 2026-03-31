#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/3/3
# @function: OCAP管理
# @version : V1
from selenium.webdriver.common.by import By
from loguru import logger
from config.global_vars import GLOBAL_VARS
from ui_pages.app_nav_page import NavigationBar
from ui_pages.app_offline_tasks import OffineTasks
from utils.table_helper import TableHelper

class OCAP(NavigationBar):
    
    def __init__(self, driver):
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._VUE_LOADING_MASK = (By.XPATH,
                                  "//div[contains(@class, 'vxe-loading') and contains(@class, 'vxe-table--loading')]")
        self._SEARCH_INPUT = (By.XPATH, "//input[@placeholder='请输入关键字']")
        self._REFRESH_TREE = (By.XPATH, "//i[@title='刷新']")  # 刷新
        self._IMPORT_OCAP = (By.XPATH, "//i[@title='导入']//input")  # 导入OCAP
        self._START_IMPORT = (By.XPATH, "//button[.//span[text()='开始导入']]")  # 开始导入
        self._EXPORT_OCAP = (By.XPATH, "//i[@title='导出']")  # 导出OCAP
        self._OCAP_ITEM = "//tbody//tr[.//span[contains(., '{}')]]"
        self._RIGHT_CLICK_FUNCTION = "//span[text()='{}']"
        self._COMMON_BUTTON = "//button[./span[contains(., '{}')]]"
        self._ALERT_CONTENT = (By.XPATH, "//p[@class='el-message__content']")
        self._SELECT_LIST = "//ul[@class='el-scrollbar__view el-select-dropdown__list']//li[./span[.='{}']]"
        self._PROCESS_LIST = "//div[@class='menu-node' and ./i[contains(@class, 'depart')] and ./div[@class='menu-label' and contains(., '{}')]]"
        self._GROUP_LIST = "//div[@class='menu-node' and ./i[contains(@class, 'equip-type')] and ./div[@class='menu-label' and contains(., '{}')]]"
        self._OCAP_LIST = "//div[@class='menu-node' and ./i[contains(@class, 'ocap-item')] and ./div[@class='menu-label' and contains(., '{}')]]"
        self._RIGHT_MORE = "//div[@class='right-more']"
        self._RIGHT_MORE_LIST = "//div[@role='tooltip' and @aria-hidden='false']//ul[contains(@class, 'more-menu')]//li[./span[contains(., '{}')]]"

        # 离线任务页面
        self._TAB_IMPORT = (By.XPATH, "//div[@id='tab-import']")

        super().__init__(driver)
        self.click_page_item("OCAP 管理")
        self.table_helper = TableHelper(self.driver)

    def import_ocap(self, file_path):
        """
        导入OCAP
        :param file_path: 导入文件地址
        """
        self.upload_file_by_selenium(self._IMPORT_OCAP, file_path)
        self.click(self._START_IMPORT)
        res = False
        if self.get_text(self._ALERT_CONTENT) == "导入任务创建成功，请在任务列表查看导入结果！":
            offline_tasks = OffineTasks(self.driver)
            res = offline_tasks.import_task_result()
            self.click_page_item("OCAP 管理")
            self.click(self._REFRESH_TREE)
            self.sleep()
        GLOBAL_VARS["app_operation_records"].append("导入数据文件")
        return res

    def add_group(self, group_info):
        """
        添加OCAP分组
        :param group_info: 分组信息
        """
        self.select_process(group_info['分区'])
        if not self.get_element((By.XPATH, self._GROUP_LIST.format(group_info['分组'])), raise_exception=False):
            input_group_name = (By.XPATH, "//div[@aria-label='新增分组']//input")
            ensure_button = (By.XPATH, f"//div[@aria-label='新增分组']{self._COMMON_BUTTON.format('确定')}")

            self.hover((By.XPATH, f"{self._PROCESS_LIST.format(group_info['分区'])}{self._RIGHT_MORE}"))
            self.click((By.XPATH, self._RIGHT_MORE_LIST.format("新增分组")))
            self.input(input_group_name, group_info["分组"])
            self.click(ensure_button)
            GLOBAL_VARS["app_operation_records"].append("保存OCAP")
            self.sleep(2)
        else:
            logger.info("分组已存在，跳过创建。")

    def add_ocap(self, ocap_info):
        """
        新增OCAP
        :param ocap_info: OCAP信息
        :return:
        """
        ocap_info_region = "//div[@class='ocap-edit']//div[@class='ocap-info']"
        input_ocap_name = (By.XPATH, f"{ocap_info_region}/div[./span[contains(., 'OCAP名称：')]]//input")
        open_spc_button = (By.XPATH, f"{ocap_info_region}/div[./span[contains(., 'SPC：')]]//button")

        self.select_process(ocap_info["分区"])
        self.add_group(ocap_info)
        self.hover((By.XPATH, f"{self._GROUP_LIST.format(ocap_info['分组'])}{self._RIGHT_MORE}"))
        self.click((By.XPATH, self._RIGHT_MORE_LIST.format("新增OCAP")))
        self.input(input_ocap_name, ocap_info["OCAP名称"])

        if spc := ocap_info.get("SPC信息"):
            self.click(open_spc_button)
            self._set_spc(spc)

        self._add_ocap_alarm(ocap_info["报警信息"])
        self.click((By.XPATH, self._COMMON_BUTTON.format("保存")))
        GLOBAL_VARS["app_operation_records"].append("保存OCAP数据")
        return self.get_text(self._ALERT_CONTENT)

    def _set_spc(self, spc_info):
        """
        设置OCAP作用的SPC
        :param spc_info: spc信息
        :return:
        """
        ensure_button = (By.XPATH, f"//div[@class='el-dialog wildcard-select']{self._COMMON_BUTTON.format('确定')}")
        select_spc_window = "//div[@class='el-dialog wildcard-select']//div[@class='wildcard-select-detail']"
        selectBy = (By.XPATH, f"{select_spc_window}//div[@class='flex-between']//input")
        spc_list = select_spc_window + "//div[@class='left-select']//div[@data-value='{}']"
        move_to_right = (By.XPATH,
                         f"{select_spc_window}//div[@class='operation-container']//button[contains(@class, 'next')]")
        add_relation_button = (By.XPATH, f"{select_spc_window}{self._COMMON_BUTTON.format('新增')}")
        relationship_input = f"({select_spc_window}" + "//div[contains(@class, 'match-tree')]//input)[{}]"

        if spc_info["SPC匹配方式"] == "选择":
            locator = (By.XPATH, self._SELECT_LIST.format("选择"))
            if "selected" not in self.get_element_attribute(locator, "class"):
                self.click(selectBy)
                self.click(locator)
            for spc in spc_info["SPC"]:
                self.ctrl_click((By.XPATH, spc_list.format(spc)))
            self.click(move_to_right)
        elif spc_info["SPC匹配方式"] == "匹配":
            locator = (By.XPATH, self._SELECT_LIST.format("匹配"))
            if "selected" not in self.get_element_attribute(locator, "class"):
                self.click(selectBy)
                self.click(locator)
            express_list = spc_info["公式"].split(" ")
            express_count = express_list.count("And") + express_list.count("Or")
            for i in range(express_count):
                self.click(add_relation_button)
            for i, value in enumerate(express_list):
                i += 1
                if (i + 1) % 3 == 0 and (i + 1) // 3 > 0:
                    self.input((By.XPATH, relationship_input.format(i)), value)
                else:
                    self.click((By.XPATH, relationship_input.format(i)))
                    self.click((By.XPATH, self._SELECT_LIST.format(value)))
        elif spc_info["SPC匹配方式"] == "全部":
            locator = (By.XPATH, self._SELECT_LIST.format("全部"))
            if "selected" not in self.get_element_attribute(locator, "class"):
                self.click(selectBy)
                self.click(locator)
        self.click(ensure_button)

    def _add_ocap_alarm(self, alarm_info):
        """
        设置OCAP报警信息
        :param alarm_info: 报警信息
        :return:
        """
        add_alarm = (By.XPATH,
                     f"//div[@class='ocap-edit']//div[@class='alarm-setting']{self._COMMON_BUTTON.format('新增')}")
        input_alarm_name = (By.XPATH, "//div[@aria-label='新增报警']//input")
        add_alarm_ensure = (By.XPATH, f"//div[@aria-label='新增报警']{self._COMMON_BUTTON.format('确定')}")

        self.click(add_alarm)
        self.input(input_alarm_name, alarm_info["报警名称"])
        self.click(add_alarm_ensure)
        self._edit_alarm_settings(alarm_info)

    def _edit_alarm_settings(self, setting_data):
        """
        配置Alarm设置信息
        :param setting_data: 设置数据
        :return:
        """
        alarm_level_region = "//div[@class='ocap-edit']//div[@class='alarm-setting']//div[@class='alarm-level']"
        alarm_action_region = "//div[@class='ocap-edit']//div[@class='alarm-setting']//div[@class='alarm-action-config']"
        # alarm_trigger_region = f"//div[@class='ocap-edit']//div[@class='alarm-setting']//div[contains(@class, 'alarm-trigger')]"
        select_alarm_level = f"({alarm_level_region}" + "//input)[{}]"
        select_action = alarm_action_region + "//div[@class='flex-align-center' and ./div/label/span[contains(., '{}')]]"  # 邮件、企业微信
        select_reciver = "//div[@aria-label='选择报警接收人']//div[@data-value='{}']"
        move_to_right = (By.XPATH, "//div[@aria-label='选择报警接收人']//div[@class='operation-container']//button[contains(@class, 'next')]")
        reciver_ensure_button = (By.XPATH, f"//div[@aria-label='选择报警接收人']{self._COMMON_BUTTON.format('确定')}")
        select_hold_action = alarm_action_region + "//div[@class='hold-action']//div[@class='el-form-item grid-item el-form-item--small' and ./label[@for='{}']]//input"  # SMS、holdLot、holdTool、holdChamber、stopRun

        level_map = {
            "LCL": "1",
            "UCL": "2",
            "LML": "3",
            "UML": "4",
            "LSL": "5",
            "USL": "6",
        }
        for level in setting_data["报警等级"]:
            if index := level_map.get(level):
                self.click((By.XPATH, select_alarm_level.format(index)))

        for key, value in setting_data["报警方式"].items():
            if value:
                if key in ["邮件", "企业微信"]:
                    self.click((By.XPATH, f"{select_action.format(key)}//input"))
                    self.click((By.XPATH, f"{select_action.format(key)}//button"))
                    for reciver in value:
                        locator = (By.XPATH, select_reciver.format(reciver))
                        ele = self.get_element(locator)
                        self.execute_js("arguments[0].scrollIntoView({block: 'center'});", ele)
                        self.ctrl_click(locator)
                    self.click(move_to_right)
                    self.click(reciver_ensure_button)
                else:
                    self.click((By.XPATH, select_hold_action.format(key)))
                    self.click((By.XPATH, self._SELECT_LIST.format(value)))

    def publish_ocap(self, version="草稿-1.0") -> str:
        """
        发布ocap
        :param version: ocap版本
        :return: str
        """
        name_cell = (By.XPATH, self._OCAP_ITEM.format(version))
        self.right_click(name_cell)
        self.click((By.XPATH, self._RIGHT_CLICK_FUNCTION.format("提交发布")))
        self.click((By.XPATH, f"//div[@aria-label='提示']{self._COMMON_BUTTON.format('确定')}"))
        res_text = self.get_text(self._ALERT_CONTENT)
        self.wait_element_disappear(self._ALERT_CONTENT)
        GLOBAL_VARS["app_operation_records"].append("切换OCAP状态")
        return res_text

    def unpublish_ocap(self, version="草稿-1.0"):
        """
        取消发布ocap
        :param version: ocap版本
        :return:
        """
        name_cell = (By.XPATH, self._OCAP_ITEM.format(version))
        self.right_click(name_cell)
        self.click((By.XPATH, self._RIGHT_CLICK_FUNCTION.format("取消发布")))
        self.click((By.XPATH, f"//div[@aria-label='提示']{self._COMMON_BUTTON.format('确定')}"))
        res_text = self.get_text(self._ALERT_CONTENT)
        self.wait_element_disappear(self._ALERT_CONTENT)
        GLOBAL_VARS["app_operation_records"].append("切换OCAP状态")
        return res_text

    def select_process(self, process_name):
        """
        选择分区
        :param process_name: 分区名
        """
        self.click((By.XPATH, self._PROCESS_LIST.format(process_name)))

    def select_group(self, group_name):
        """
        选择分组
        :param group_name: 分组名
        """
        self.click((By.XPATH, self._GROUP_LIST.format(group_name)))

    def select_ocap(self, ocap_name):
        """
        选择OCAP
        :param ocap_name: OCAP名
        """
        self.click((By.XPATH, self._OCAP_LIST.format(ocap_name)))
