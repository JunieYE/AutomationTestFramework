#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/2/24
# @function: 总览
# @version : V1
from loguru import logger
from selenium.webdriver.common.by import By
from ui_pages.iot_nav_page import NavigationBar
from utils.table_helper import TableHelper
from config.global_vars import GLOBAL_VARS


class Overview(NavigationBar):

    def __init__(self, driver):
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._COMMON_BUTTON = "//button[.//span[text()='{}']]"
        self._REFRESH_BUTTON = (By.XPATH, "//div[@class='overview-tree']//i[@class='el-icon text-color-cyan']")
        self._EQP_INFO_EXP = (By.XPATH, "//li[text()='机台信息导出']")
        self._CHECK_EQP = "//div[@aria-label='机台导出']//span[text()='{}']/ancestor::tr//td[contains(@class, 'col--checkbox')]"

        super().__init__(driver)
        self.click_page_item("总览")

    def refresh_tree(self):
        self.click(self._REFRESH_BUTTON)

    def search(self, keyword: str) -> None:
        """
        在搜索框输入关键字并点击搜索
        """
        search_input = (By.XPATH, "//input[@placeholder='请输入分区、机台号或类型']")
        search_button = (By.XPATH, self._COMMON_BUTTON.format("搜索"))

        self.input(search_input, keyword)
        self.click(search_button)

    def import_eqp(self, file_path: str) -> None:
        """
        导入机台
        :param file_path: 导入文件地址
        """
        import_button = (By.XPATH, self._COMMON_BUTTON.format("导入"))
        import_equipment_button = (By.XPATH, f"{self._COMMON_BUTTON.format('浏览')}/following-sibling::input")
        next_step_button = (By.XPATH, self._COMMON_BUTTON.format("下一步"))
        import_window = (By.XPATH, "//div[@aria-label='机台导入']//div[@class='el-scrollbar']")
        start_import_button = (By.XPATH, self._COMMON_BUTTON.format("开始导入"))
        ensure_button = (By.XPATH, f"//div[@aria-label='机台导入']{self._COMMON_BUTTON.format('确定')}")

        self.click(import_button)
        self.upload_file_by_selenium(import_equipment_button, file_path)
        self.click(next_step_button)
        self.get_element(import_window, wait_type="visibility")
        self.click(start_import_button)
        self.get_element(ensure_button, wait_type="clickable").click()

class Sidebar(NavigationBar):

    def __init__(self, driver):
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._MSG_CONTENT = (By.XPATH, "//p[@class='el-message__content']")  # 消息弹窗内容
        self._COMMON_BUTTON = "//button[.//span[text()='{}']]"

        self._PROCESS_LIST = "//div[@role='treeitem' and contains(@data-key, 'process')]"  # 分区列表
        self._PROCESS_REGION = "//div[contains(@class, 'is-expanded') and contains(@data-key, 'process')]"
        self._EQP_TYPE_REGION = f"{self._PROCESS_REGION}//div[contains(@data-key, 'equipment_type')]"  # 机台类型列表
        self._EQUPIMENT_REGION = f"{self._PROCESS_REGION}//div[contains(@class, 'is-expanded') and contains(@data-key, 'equipment_type')]//div[contains(@data-key, 'equipment')]"  # 机台列表
        self._ADD_TYPE_EQP_BUTTON = (By.XPATH, "//*[name()='svg' and @p-id='16020']")  # 新增机台类型/机台按钮

        super().__init__(driver)
        self.click_page_item("总览")

    def search_eqp(self, keyword: str) -> None:
        """
        搜索机台号
        :param keyword: 搜索的关键词
        """
        search_input = (By.XPATH, "//input[@placeholder='请输入关键字']")

        self.input(search_input, keyword)

    def get_process_list(self):
        """
        获取现有分区列表
        :return: 分区列表
        """
        return self.get_all_elements_text((By.XPATH, f"{self._PROCESS_LIST}/div[1]//span"))

    def get_eqp_type_list(self):
        """
        获取现有机台类型列表
        :return: 机台类型列表
        """
        return self.get_all_elements_text((By.XPATH, self._EQP_TYPE_REGION))

    def get_eqp_list(self):
        """
        获取现有机台列表
        :return: 机台列表
        """
        return self.get_all_elements_text((By.XPATH, self._EQUPIMENT_REGION))

    def select_process(self, process_name):
        """
        选择分区
        :param process_name: 分区名
        """
        process_path = (By.XPATH, f"{self._PROCESS_LIST[:-1]} and ./div[@class='el-tree-node__content']//span[text()='{process_name}']]")
        attr_str = self.get_element_attribute(process_path, "class")
        if "is-expanded" in attr_str:
            return
        self.click(process_path, 30)
        self.sleep()

    def select_eqp_type(self, eqp_type):
        """
        选择机台类型
        :param eqp_type: 机台类型
        """
        eqp_type_path = (By.XPATH, f"{self._EQP_TYPE_REGION[:-1]} and ./div[@class='el-tree-node__content']//span[text()='{eqp_type}']]")
        attr_str = self.get_element_attribute(eqp_type_path, "class")
        if "is-current" in attr_str and "is-expanded" in attr_str:
            return
        self.click(eqp_type_path, 30)
        self.sleep()

    def select_eqp(self, eqp_name):
        """
        选择机台
        :param eqp_name: 机台名
        """
        eqp_path = (By.XPATH, f"{self._EQUPIMENT_REGION[:-1]} and ./div[@class='el-tree-node__content']//span[text()='{eqp_name}']]")
        self.click(eqp_path, 30)
        self.sleep()

    def add_process(self, process_name: str) -> None:
        """
        新增分区
        :param process_name: 分区名称
        """
        add_process_button = (By.XPATH, "//i[@class='el-icon text-color-primary']")  # 新增分区按钮
        # 新增分区弹窗
        input_process_name = (By.XPATH, "//div[@aria-label='新增分区']//input")  # 分区名称
        process_submit_button = (By.XPATH, f"//div[@aria-label='新增分区']{self._COMMON_BUTTON.format('提交')}")  # 提交
        cancel_button = (By.XPATH, f"//div[@aria-label='新增分区']{self._COMMON_BUTTON.format('取消')}")  # 取消

        self.click(add_process_button)
        self.input(input_process_name, process_name)
        self.click(process_submit_button)
        self.wait_loading_done(self._LOADING_MASK)
        msg_text = self.get_text(self._MSG_CONTENT, 30)
        if msg_text != "新增成功":
            self.click(cancel_button)
        else:
            GLOBAL_VARS["iot_operation_records"].append("新增分区")

    def add_type(self, eqp_type: str) -> None:
        """
        新增机台类型
        :param eqp_type: 机台类型
        """
        # 新增机台类型弹窗
        input_type_name = (By.XPATH, "//div[@aria-label='新增机台类型']//input")  # 机台类型
        type_submit_button = (By.XPATH, f"//div[@aria-label='新增机台类型']{self._COMMON_BUTTON.format('提交')}")  # 提交
        cancel_button = (By.XPATH, f"//div[@aria-label='新增机台类型']{self._COMMON_BUTTON.format('取消')}")  # 取消

        self.click(self._ADD_TYPE_EQP_BUTTON)
        self.input(input_type_name, eqp_type)
        self.click(type_submit_button)
        self.wait_loading_done(self._LOADING_MASK)
        msg_text = self.get_text(self._MSG_CONTENT, 30)
        if msg_text != "新增成功":
            self.click(cancel_button)
        else:
            GLOBAL_VARS["iot_operation_records"].append("新增机台类型")

    def add_eqp(self, eqp_data: dict):
        """
        新增机台
        :param eqp_data: 机台信息
        :return:
        """
        # 新增机台弹窗
        eqp_id = (By.XPATH, "//label[text()='机台号:']/following-sibling::div//input")  # 机台号
        agreement = (By.XPATH, "//label[text()='协议:']/following-sibling::div//input")  # 协议
        agr_item = "//span[text()='{}']"  # 协议列表
        version = (By.XPATH, "//label[text()='版本号:']/following-sibling::div//input")  # 版本号
        weight = (By.XPATH, "//label[text()='权重:']/following-sibling::div//input")  # 权重
        submit_button = (By.XPATH, f"//div[@aria-label='新增机台']{self._COMMON_BUTTON.format('提交')}")  # 提交
        cancel_button = (By.XPATH, f"//div[@aria-label='新增机台']{self._COMMON_BUTTON.format('取消')}")  # 取消

        required_fields = ['机台号', '协议']
        missing_fields = [field for field in required_fields if not eqp_data.get(field)]
        if missing_fields:
            raise ValueError(f"机台必要信息不足，缺少字段：{', '.join(missing_fields)}")

        agr_xpath = (By.XPATH, agr_item.format(eqp_data['协议']))

        self.sleep()
        self.click(self._ADD_TYPE_EQP_BUTTON)
        self.input(eqp_id, eqp_data['机台号'])
        self.click(agreement)
        self.sleep(2)
        self.click(agr_xpath)

        optional_fields = {
            version: eqp_data.get('版本号'),
            weight: eqp_data.get('权重')
        }

        for locator, value in optional_fields.items():
            if value:
                self.input(locator, value)

        self.click(submit_button)
        self.wait_loading_done(self._LOADING_MASK)
        msg_text = self.get_text(self._MSG_CONTENT, 30)
        if msg_text != "新增成功":
            self.click(cancel_button)
        else:
            GLOBAL_VARS["iot_operation_records"].append("新增机台")
        return msg_text

class Equipment(NavigationBar):

    def __init__(self, driver):
        # 通用变量
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._JCOMBOBOX = "//div[@class='el-popper is-pure is-light el-select__popper' and @aria-hidden='false']//span[text()='{}']"  # 激活的下拉列表
        self._COMMON_BUTTON = "//button[.//span[text()='{}']]"
        self._MSG_BOX_CONTENT = (By.XPATH, "//div[@class='el-overlay-message-box']//div[@class='el-message-box__message']//p")
        self._MSG_BOX_ENSURE_BUTTON = (By.XPATH, "//div[@class='el-overlay-message-box']//button[@class='el-button el-button--primary']")  # 二次确认提醒弹窗确认按钮
        self._MENU = "//div[@role='tooltip' and @aria-hidden='false']//ul[@role='menu']//span[text()='{}']"
        self._LISTBOX = "//div[@role='tooltip' and @aria-hidden='false']//ul[@role='listbox']//span[text()='{}']"
        self._EQP_NAV_TABS = "//div[@class='container-right']//div[@role='tablist']//div[text()='{}']"  # 机台总览页面的导航栏，概况、采集规则、执行脚本、MES交互
        self._MSG_CONTENT = (By.XPATH, "//p[@class='el-message__content']")  # 消息弹窗内容
        self._INPUT_SCRIPT_CONTENT = (By.XPATH, "//div[contains(@aria-label, '设置脚本')]//textarea")  # 设置脚本弹窗中的文本输入区域
        self._SCRIPT_SUBMIT = (By.XPATH, f"//div[contains(@aria-label, '设置脚本')]{self._COMMON_BUTTON.format('提交')}")

        # 机台概况
        self._OVERVIEW_ITEMS_BUTTON = "//button[.//span[contains(normalize-space(.), '{}')]]"  # 右侧功能菜单(上线、下线、添加端口、Module配置、机台性能测试、参数列表配置)
        self._EDIT_PORT_BUTTON = "//button[.//span[text()='配置'] and ./parent::div[./preceding-sibling::div[text()=' {}: ']]]"  # 配置端口
        self._DELETE_PORT_BUTTON = "//button[.//span[text()='删除'] and ./parent::div[./preceding-sibling::div[text()=' {}: ']]]"  # 删除端口

        # 端口配置
        self._INPUT_PORT_ITEM = "//label[text()='{}:']/following-sibling::div//input"
        self._INPUT_PORT_ITEM2 = "//span[text()='{}']/preceding-sibling::span//input"
        self._ADVANCED_OPTIONS = (By.XPATH, "//span[text()='高级选项']")
        self._TRID_MIN = (By.XPATH, "(//div[text()='TRID范围:']/parent::div//input)[1]")  # TRID左区间
        self._TRID_MAX = (By.XPATH, "(//div[text()='TRID范围:']/parent::div//input)[2]")  # TRID右区间
        self._CREATE_PARAMETER_LIST = (By.XPATH, "//div[@class='align-right']//label//span[@class='el-checkbox__inner']")  # 创建参数列表
        self._PORT_SUBMIT = (By.XPATH, f"//div[contains(@aria-label, '端口配置')]{self._COMMON_BUTTON.format('提交')}")
        self._PORT_CANCEL = (By.XPATH, f"//div[contains(@aria-label, '端口配置')]{self._COMMON_BUTTON.format('取消')}")

        # Module配置弹窗
        self._MODULE_REGION = "//div[@aria-label='Module配置']"  # module区域基础定位
        self._MODULE_LIST = f"{self._MODULE_REGION}//table//tbody"  # module列表
        self._MODULE_ITEMS_BUTTON = self._MODULE_REGION + self._COMMON_BUTTON
        self._IMPORT_MODULE = (By.XPATH, f"{self._MODULE_REGION}//input[@class='el-upload__input']")  # 导入MUDOLE
        self._INPUT_MODULE_INFO = f"({self._MODULE_LIST}" + "//input)[{}]"  # 输入ModuleName/MesModuleName/TraceID/UnitMapping
        self._SAVE_EDIT = (By.XPATH, f"(({self._MODULE_LIST}//input//ancestor::tr//td)[5]//i)[1]")  # 保存编辑
        self._CLOSE_MODULE_WINDOW_BUTTON = (By.XPATH, f"{self._MODULE_REGION}//button[@aria-label='关闭此对话框']")  # 关闭module配置弹窗

        # 机台参数列表弹窗
        self._PARAMS_ITEMS_BUTTON = f"//div[@aria-label='机台参数列表']{self._COMMON_BUTTON}"  # 批量编辑/批量删除/下载模板/导入/导出/新增

        # 采集规则
        self._RULE_REGION = "//div[@class='zeta-layout-box' and ./div//div[@class='left title' and text()='采集规则']]"  # 采集规则区域基础定位
        self._RULE_LIST = f"{self._RULE_REGION}//table//tbody"  # 采集规则列表
        self._ENGINE_START_STOP_BUTTON = (By.XPATH, f"{self._RULE_REGION}//button[./span[text()='一键启停']]")  # 一键启停
        self._IMPORT_RULE = (By.XPATH, f"({self._RULE_REGION}//div[@class='zeta-action-bar']//div//i)[1]")  # 导入规则
        self._EXPORT_RULE = (By.XPATH, f"({self._RULE_REGION}//div[@class='zeta-action-bar']//div//i)[2]")  # 导出规则

        # 新增/编辑采集规则弹窗
        self._RULE_WINDOW = "//div[contains(@aria-label, '采集规则')]"
        self._INPUT_RULE_ITEM = self._RULE_WINDOW + "//input[./ancestor::div[./preceding-sibling::div[./label[text()='{}:']]]]"
        self._RULE_CHECK_BOX = self._RULE_WINDOW + "//input[./ancestor::span[./following-sibling::span[text()='{}']]]"
        self._RULE_SUBMIT_BUTTON = (By.XPATH, f"{self._RULE_WINDOW}{self._COMMON_BUTTON.format('提交')}")  # 新增/修改采集规则提交
        self._RULE_CANCEL_BUTTON = (By.XPATH, f"{self._RULE_WINDOW}{self._COMMON_BUTTON.format('取消')}")  # 新增/修改采集规则取消

        # 采集事件
        self._EVENT_ACTION_BAR = "//div[@class='zeta-action-bar' and ./div//span[text()='采集事件']]"  # 采集事件区域基础定位
        self._VIRTUAL_EVENT = (By.XPATH, f"{self._EVENT_ACTION_BAR}//div[@class='right']//i[1]")  # 规则虚拟事件
        self._ADD_EVENT = (By.XPATH, f"{self._EVENT_ACTION_BAR}//div[@class='right']//i[2]")  # 新增事件
        self._EVENT_LIST = f"{self._EVENT_ACTION_BAR}//following-sibling::div//table//tbody"  # 采集事件列表

        # 新增/编辑采集事件弹窗
        self._EVENT_WINDOW = "//div[contains(@aria-label, '事件')]"
        self._INPUT_EVENT_ITEM = self._EVENT_WINDOW + "//input[./ancestor::div[./preceding-sibling::div[./label[text()='{}:']]]]"
        self._EVENT_SUBMIT_BUTTON = (By.XPATH, f"{self._EVENT_WINDOW}{self._COMMON_BUTTON.format('提交')}")  # 新增/修改采集事件提交
        self._EVENT_CANCEL_BUTTON = (By.XPATH, f"{self._EVENT_WINDOW}{self._COMMON_BUTTON.format('取消')}")  # 新增/修改采集事件取消

        # 新增/编辑事件元素弹窗
        self._ELEMENT_WINDOW = "//div[contains(@aria-label, '元素')]"
        self._INPUT_ELEMENT_ITEM = self._ELEMENT_WINDOW + "//input[./ancestor::div[./preceding-sibling::div[./label[text()='{}:']]]]"
        self._ELEMENT_SUBMIT_BUTTON = (By.XPATH, f"{self._ELEMENT_WINDOW}{self._COMMON_BUTTON.format('提交')}")  # 新增/修改采集事件提交
        self._ELEMENT_CANCEL_BUTTON = (By.XPATH, f"{self._ELEMENT_WINDOW}{self._COMMON_BUTTON.format('取消')}")  # 新增/修改采集事件取消

        # 属性设置
        self._ATTRIBUTE_ACTION_BAR = "//div[@class='zeta-action-bar' and ./div//span[text()='属性设置']]"  # 属性设置区域基础定位
        self._SET_ATTRIBUTE_BUTTON = (By.XPATH, f"{self._ATTRIBUTE_ACTION_BAR}//div[@class='right']//i")  # 属性设置按钮
        self._SET_ATTRIBUTE_SCRIPT_BUTTON = (By.XPATH,
                                              f"{self._ATTRIBUTE_ACTION_BAR}//following-sibling::div//tbody//td[3]//i[1]")  # 属性设置添加脚本

        # 属性设置弹窗
        self._ATTRIBUTE_WINDOW = "//div[contains(@aria-label, '属性')]"
        self._INPUT_ATTRIBUTE_ITEM = self._ATTRIBUTE_WINDOW + "//input[./ancestor::div[./preceding-sibling::div[./label[text()='{}:']]]]"  # 收值持续、收值间隔
        self._ATTRIBUTE_SUBMIT_BUTTON = (By.XPATH, f"{self._ATTRIBUTE_WINDOW}{self._COMMON_BUTTON.format('提交')}")  # 设置/修改属性提交
        self._ATTRIBUTE_CANCEL_BUTTON = (By.XPATH, f"{self._ATTRIBUTE_WINDOW}{self._COMMON_BUTTON.format('取消')}")  # 设置/修改属性取消

        # 采集参数
        self._RULE_PARAMS_ACTION_BAR = "//div[@class='zeta-action-bar' and ./div//span[text()='采集参数']]"  # 采集参数区域基础定位
        self._RULE_PARAMS_RIGHT_BUTTON = f"{self._RULE_PARAMS_ACTION_BAR}//div[@class='right']//i"  # 参数脚本设置、管理规则参数

        # 管理规则参数弹窗
        self._RULE_PARAM_WINDOW = "//div[contains(@aria-label, '管理规则参数')]"
        self._SELECT_PARAM_LIST = (By.XPATH, f"{self._RULE_PARAM_WINDOW}//input[@class='el-select__input']")  # 切换参数列表
        self._INPUT_FREQUENCY = (By.XPATH, f"{self._RULE_PARAM_WINDOW}//input[@type='number']")  # 输入采集频率
        self._SET_TO_ALL = (By.XPATH, f"{self._RULE_PARAM_WINDOW}//button[contains(normalize-space(.), '设定全部参数')]")  # 设定全部参数
        self._SELECT_ALL_UPPER = (By.XPATH, f"{self._RULE_PARAM_WINDOW}//div[@class='mt10']//span[@title='全选/取消']")  # 全选/取消全选
        self._SELECT_OLD_PARAM = self._RULE_PARAM_WINDOW + "//div[@class='mt10']//tbody//td[4]//span[text()='{}']"  # 定位单个参数
        self._DOWNWARD_TO_LIST = (By.XPATH, f"{self._RULE_PARAM_WINDOW}//div[@class='container-item center']//button[2]")  # 添加到下方列表中
        self._CLOSE_RULE_PARAM_WINDOW = (By.XPATH, f"{self._RULE_PARAM_WINDOW}//button[@aria-label='关闭此对话框']")  # 关闭规则参数管理弹窗

        super().__init__(driver)
        self.wait_loading_done(self._LOADING_MASK)
        self.table_helper = TableHelper(self.driver)

    def switch_navlist(self, nav_name):
        """
        切换机台显示页面（概况、采集规则、执行脚本、MES交互）
        :param nav_name: 页面名称
        """
        self.click((By.XPATH, self._EQP_NAV_TABS.format(nav_name)))
        self.wait_loading_done(self._LOADING_MASK)

    def add_port(self, port_data: dict) -> str:
        """
        添加端口
        :param port_data: 包含端口信息的字典
        :return: str
        """
        if not port_data.get("端口名") or not port_data.get("DeviceID") or not port_data.get("主机")or not port_data.get("端口"):
            return "端口缺少主要信息，请检查！"

        self.click((By.XPATH, self._OVERVIEW_ITEMS_BUTTON.format("添加端口")))

        # 输入端口名
        self.input((By.XPATH, self._INPUT_PORT_ITEM.format("端口名")), port_data["端口名"])

        # 选择协议
        if protocol := port_data.get("协议"):
            self.click((By.XPATH, self._INPUT_PORT_ITEM.format("协议")))
            self.click((By.XPATH, self._JCOMBOBOX.format(protocol)))

        # 主端口
        if port_data.get("主端口"):
            elem = self.get_element((By.XPATH, self._INPUT_PORT_ITEM2.format("主端口")))
            if not elem.is_selected():
                self.click((By.XPATH, self._INPUT_PORT_ITEM2.format("主端口")))

        # 输入设备ID和主机
        basic_info = ["DeviceID", "主机", "端口"]
        for info in basic_info:
            self.input((By.XPATH, self._INPUT_PORT_ITEM.format(info)), port_data.get(info))
            if info == "主机":
                self.click((By.XPATH, self._LISTBOX.format(port_data.get(info))))

        senior_select = ["连接模式", "CEID", "DATAID", "ReportID", "SVID", "TRID", "DSPER", "TOTSMP", "REPGSZ"]
        senior_input = ["T3", "T5", "T6", "T7", "T8", "LinkTestTime", "TRID范围min", "TRID范围max", "DCP订阅时长"]

        for select_name in senior_select:
            if select_str := port_data.get(select_name):
                self.click((By.XPATH, self._INPUT_PORT_ITEM.format(select_name)))
                self.click((By.XPATH, self._JCOMBOBOX.format(select_str)))

        for input_name in senior_input:
            if input_str := port_data.get(input_name):
                if input_name == "TRID范围min":
                    self.input(self._TRID_MIN, int(input_str))
                elif input_name == "TRID范围max":
                    self.input(self._TRID_MAX, int(input_str))
                else:
                    self.input((By.XPATH, self._INPUT_PORT_ITEM.format(input_name)), int(input_str))

        # 创建参数列表
        if port_data.get("创建参数列表"):
            self.click(self._CREATE_PARAMETER_LIST)

        # 提交端口
        self.click(self._PORT_SUBMIT)
        self.wait_loading_done(self._LOADING_MASK)
        msg_text = self.get_text(self._MSG_CONTENT, 30)
        if msg_text != "新增成功":
            self.click(self._PORT_CANCEL)
        else:
            GLOBAL_VARS["iot_operation_records"].append("添加端口配置")
        return msg_text

    def edit_port(self, port_data: dict) -> str:
        """
        配置端口
        :param port_data: 包含端口信息的字典
        """
        self.click((By.XPATH, self._EDIT_PORT_BUTTON.format(port_data.get("端口名"))))

        if port_data.get("主端口"):
            elem = self.get_element((By.XPATH, self._INPUT_PORT_ITEM.format("主端口")))
            if not elem.is_selected():
                self.click((By.XPATH, self._INPUT_PORT_ITEM.format("主端口")))

        basic_info = ["DeviceID", "主机", "端口"]
        for info in basic_info:
            if input_str := port_data.get(info):
                self.input((By.XPATH, self._INPUT_PORT_ITEM.format(info)), input_str)

        self.click(self._ADVANCED_OPTIONS)
        self.sleep(3)

        senior_select = ["连接模式", "CEID", "DATAID", "ReportID", "SVID", "TRID", "DSPER", "TOTSMP", "REPGSZ"]
        senior_input = ["T3", "T5", "T6", "T7", "T8", "LinkTestTime", "TRID范围min", "TRID范围max", "DCP订阅时长"]

        for select_name in senior_select:
            if select_str := port_data.get(select_name):
                self.click((By.XPATH, self._INPUT_PORT_ITEM.format(select_name)))
                self.click((By.XPATH, self._JCOMBOBOX.format(select_str)))

        for input_name in senior_input:
            if input_str := port_data.get(input_name):
                if input_name == "TRID范围min":
                    self.input(self._TRID_MIN, int(input_str))
                elif input_name == "TRID范围max":
                    self.input(self._TRID_MAX, int(input_str))
                else:
                    self.input((By.XPATH, self._INPUT_PORT_ITEM.format(input_name)), int(input_str))

        # 提交端口
        self.click(self._PORT_SUBMIT)
        self.wait_loading_done(self._LOADING_MASK)
        msg_text = self.get_text(self._MSG_CONTENT, 30)
        if msg_text != "修改成功":
            self.click(self._PORT_CANCEL)
        return msg_text

    def add_module(self, module_data):
        """
        添加module
        :param module_data: 包含module数据的字典
        """
        self.click((By.XPATH, self._OVERVIEW_ITEMS_BUTTON.format("Module配置")))

        for module in module_data:
            self.click((By.XPATH, self._MODULE_ITEMS_BUTTON.format("新增")))

            if not self._input_module_data(module):
                break

            if childs := module.get("child"):
                self._process_child_modules(module.get("modulename"), childs)

            self.wait_loading_done(self._LOADING_MASK)

        self.click(self._CLOSE_MODULE_WINDOW_BUTTON)

    def add_sub_module(self, father_name, module_data):
        """
        添加子 module
        :param father_name: 父模块名称
        :param module_data: 子模块数据
        :return: bool
        """
        name_cell = (By.XPATH, f"{self._MODULE_LIST}//tr[./td[1]//span[text()='{father_name}']]")
        operation_cell = self.table_helper.get_cell_from_table(name_cell, 5)
        operation_cell.find_element(By.XPATH, f"./div//i[1]").click()

        if not self._input_module_data(module_data):
            return False

        # 递归处理子模块中的子模块
        if childs := module_data.get("child"):
            self._process_child_modules(module_data.get("modulename"), childs)

        return True

    def _input_module_data(self, module_data):
        """
        通用模块输入数据方法
        :param module_data: 模块数据字典
        :return: bool
        """
        data_map = ["modulename", "mesmodulename", "traceid", "unitmapping"]

        if not module_data.get(data_map[0]):
            logger.error("❌ module名不能为空！")
            return False

        for index, name in enumerate(data_map):
            value = module_data.get(name)
            if value:
                self.input((By.XPATH, self._INPUT_MODULE_INFO.format(index + 1)), value)

        self.click(self._SAVE_EDIT)
        GLOBAL_VARS["iot_operation_records"].append("新增Module")
        return True

    def _process_child_modules(self, father_name, childs):
        """
        递归处理子模块
        :param father_name: 父模块名称
        :param childs: 子模块列表
        """
        for child in childs:
            self.add_sub_module(father_name, child)

    def import_params(self, list_name, file_path: str) -> None:
        """
        导入参数
        :param list_name: 参数列表名称
        :param file_path: 文件路径（需要是绝对路径）
        """
        # 参数列表配置弹窗
        params_list = "//div[@class='params']//tbody//tr//span[text()='{}']"
        import_params = (By.XPATH, "//div[@aria-label='机台参数列表']//input[@class='el-upload__input']")  # 导入参数
        select_all_params = (By.XPATH, "(//div[@class='group']//div[@class='item'])[2]//span[@title='全选/取消']//span")  # 全选参数
        add_to_left = (By.XPATH, "//div[@class='group']//i[@class='el-icon icon-move']")  # 移动到左边列表中
        close_window_button = (By.XPATH, "//div[@aria-label='机台参数列表']//button[@aria-label='关闭此对话框']")  # 关闭机台参数列表弹窗

        self.click((By.XPATH, self._OVERVIEW_ITEMS_BUTTON.format("参数列表配置")))
        self.click((By.XPATH, params_list.format(list_name)))
        self.click((By.XPATH, self._PARAMS_ITEMS_BUTTON.format("导入")))
        self.upload_file_by_selenium(import_params, file_path)
        self.click((By.XPATH, self._COMMON_BUTTON.format("下一步")))
        self.click(select_all_params)
        self.click(add_to_left)
        self.click(self._MSG_BOX_ENSURE_BUTTON)
        self.click((By.XPATH, self._COMMON_BUTTON.format("确定")))
        self.wait_loading_done(self._LOADING_MASK)
        GLOBAL_VARS["iot_operation_records"].append("编辑参数")
        self.click(close_window_button)

    def eqp_collect_settings(self, col_options):
        """
        设置机台最大采集时长、最大询问参数、最小采集间隔
        :param col_options: 设置项
        """
        eqp_col_setting_bar = "(//div[@class='left title' and text()='最大采集时长: ']//input)[{}]"  # 最大采集时长、最大询问参数、最小采集间隔
        set_map = ["最大采集时长", "最大询问参数", "最小采集间隔"]

        for index, key in enumerate(set_map):
            if value := col_options.get(key):
                self.input((By.XPATH, eqp_col_setting_bar.format(index + 1)), value)

        self.click((By.XPATH, self._COMMON_BUTTON.format("应用")))
        self.wait_loading_done(self._LOADING_MASK)
        GLOBAL_VARS["iot_operation_records"].append("更新采集时间和最大采集数")

    def add_rule(self, rule_data) -> str:
        """
        新增采集规则
        :param rule_data: 包含规则数据的字典
        :return: str
        """
        add_rule = (By.XPATH, f"({self._RULE_REGION}//div[@class='zeta-action-bar']//div//i)[3]")  # 添加规则

        for item in ["采集名称", "采集对象", "采集类型"]:
            if not rule_data.get(item):
                logger.error(f"规则缺少必要的信息：{item}，请检查后重试！")
                return f"规则缺少必要的信息：{item}，请检查后重试！"

        self.click(add_rule)
        self.input((By.XPATH, self._INPUT_RULE_ITEM.format("采集名称")), rule_data['采集名称'])
        self.click((By.XPATH, self._INPUT_RULE_ITEM.format("采集对象")))
        self.sleep()

        separate_rules = rule_data['采集对象'].split('>')
        for index, separate_rule in enumerate(separate_rules):
            locator = (By.XPATH, self._MENU.format(separate_rule))
            self.hover(locator)
            self.sleep()
            if index + 1 == len(separate_rules):
                self.double_click(locator)
        self.click((By.XPATH, self._INPUT_RULE_ITEM.format("采集类型")))
        self.click((By.XPATH, self._LISTBOX.format(rule_data['采集类型'])))

        if max_col_time := rule_data.get("最大采集时长"):
            if max_col_time == "无穷大":
                self.click((By.XPATH, self._RULE_CHECK_BOX.format("无穷大")))
            else:
                self.input((By.XPATH, f"({self._INPUT_RULE_ITEM.format('最大采集时长')})[1]"), max_col_time)

        if max_time := rule_data.get("单笔最大时长"):
            self.input((By.XPATH, self._INPUT_RULE_ITEM.format("单笔最大时长")), max_time)

        for item in ['测试', 'Realtime']:
            if rule_data.get(item):
                self.click((By.XPATH, self._RULE_CHECK_BOX.format(item)))

        self.click(self._RULE_SUBMIT_BUTTON)
        self.wait_loading_done(self._LOADING_MASK)
        msg_text = self.get_text(self._MSG_CONTENT, 30)
        if msg_text != "新增成功":
            self.click(self._RULE_CANCEL_BUTTON)
        else:
            GLOBAL_VARS["iot_operation_records"].append("新增采集规则")
        return msg_text

    def select_rule(self, rule_name):
        """
        选择并点击采集规则
        :param rule_name: 规则名
        """
        rule_cell = f"{self._RULE_LIST}//td[1]//span[text()='{rule_name}']"
        self.click((By.XPATH, rule_cell))
        self.wait_loading_done(self._LOADING_MASK)

    def add_auto_event(self, event_data) -> str:
        """
        新增采集事件
        :param event_data: 包含事件数据的字典
        :return: str
        """
        self.click(self._ADD_EVENT)

        data_map = ["类型", "SxFy", "条件"]
        for key in data_map:
            if value := event_data.get(key):
                self.click((By.XPATH, self._INPUT_EVENT_ITEM.format(key)))
                self.click((By.XPATH, self._LISTBOX.format(value)))

        data_map = ["名称", "CEID"]
        for key in data_map:
            if value := event_data.get(key):
                self.input((By.XPATH, self._INPUT_EVENT_ITEM.format(key)), value)

        self.click(self._EVENT_SUBMIT_BUTTON)
        msg_text = self.get_text(self._MSG_CONTENT, 30)
        if msg_text != "新增成功":
            self.click(self._EVENT_CANCEL_BUTTON)
        else:
            GLOBAL_VARS["iot_operation_records"].append("新增事件")
        return msg_text

    def add_erdc_event(self):
        pass

    def set_perm_attribute(self, attr_data) -> str:
        """
        PERMANENT规则属性设置
        :param attr_data: 包含属性数据的字典
        :return: str
        """
        self.click(self._SET_ATTRIBUTE_BUTTON)
        attr_map = ["收值持续", "收值间隔"]
        for key in attr_map:
            if value := attr_data.get(key):
                self.input((By.XPATH, self._INPUT_ATTRIBUTE_ITEM.format(key)), value)

        self.click(self._ATTRIBUTE_SUBMIT_BUTTON)
        self.wait_loading_done(self._LOADING_MASK)
        msg_text = self.get_text(self._MSG_CONTENT, 30)
        if msg_text != "新增成功":
            self.click(self._ATTRIBUTE_CANCEL_BUTTON)
        else:
            GLOBAL_VARS["iot_operation_records"].append("新增事件")  # 备注：用户操作记录里的操作记为新增事件，不太准确，需要确认一下是否需要更正
        return msg_text

    def edit_perm_script(self, script) -> None:
        """
        脚本编辑框中编辑脚本并保存
        :param script: 脚本内容
        """
        self.click(self._SET_ATTRIBUTE_SCRIPT_BUTTON)
        self.input(self._INPUT_SCRIPT_CONTENT, script)
        self.click(self._SCRIPT_SUBMIT)
        self.wait_loading_done(self._LOADING_MASK)
        GLOBAL_VARS["iot_operation_records"].append("修改事件")  # 备注：用户操作记录里的操作记为修改事件，不太准确，需要确认一下是否需要更正

    def add_event_elements(self, event_name, elements_data):
        """
        给指定事件添加元素（可编辑或新增）
        :param event_name: 事件名称
        :param elements_data: 元素数据列表，每项为 dict，包含元素名称、Report、位置等字段
        """
        name_cell = (By.XPATH, f"{self._EVENT_LIST}//tr[./td[2]//div[text()='{event_name}']]")
        expand_cell = self.table_helper.get_cell_from_table(name_cell, 1)
        expand_cell.click()

        self.wait_loading_done(self._LOADING_MASK)
        existing_names = self.get_all_elements_text((By.XPATH, f"({self._EVENT_LIST}//tr)[2]//tbody//tr//td[1]//div"))

        for element_data in elements_data:
            element_name = element_data.get("元素名称")

            if not element_name:
                logger.warning("元素数据缺少 '元素名称' 字段，跳过该项")
                continue

            if element_name in existing_names:
                self._edit_element(element_name, element_data)
            else:
                self._add_element(element_data)

            self.click(self._ELEMENT_SUBMIT_BUTTON)
            self.wait_loading_done(self._LOADING_MASK)
            msg_text = self.get_text(self._MSG_CONTENT, 30)
            if msg_text == "新增成功":
                GLOBAL_VARS["iot_operation_records"].append("新增元素")
            elif msg_text == "修改成功":
                GLOBAL_VARS["iot_operation_records"].append("修改元素")
            else:
                self.click(self._ELEMENT_CANCEL_BUTTON)

    def _edit_element(self, element_name, element_data):
        """编辑已有元素"""
        try:
            name_cell = (By.XPATH, f"({self._EVENT_LIST}//tr)[2]//tbody//tr[./td[1]//div[text()='{element_name}']]")
            operation_cell = self.table_helper.get_cell_from_table(name_cell, 4)
            operation_cell.find_element(By.XPATH, "./div//i[1]").click()

            for key in ["Report", "位置"]:
                self.input((By.XPATH, self._INPUT_ELEMENT_ITEM.format(key)), element_data.get(key, ""))
        except Exception as e:
            logger.error(f"编辑元素 '{element_name}' 时出错: {e}")

    def _add_element(self, element_data):
        """新增元素"""
        try:
            self.click((By.XPATH, f"({self._EVENT_LIST}//tr)[2]//thead//th[4]//i"))  # 点击新增按钮
            for key, value in element_data.items():
                self.input((By.XPATH, self._INPUT_ELEMENT_ITEM.format(key)), value)
        except Exception as e:
            logger.error(f"新增元素 '{element_data.get('元素名称')}' 时出错: {e}")

    def rule_params_manage(self, frequency=None):
        """
        规则参数管理
        :param frequency: 参数的采集频率
        """
        elems = self.get_elements((By.XPATH, self._RULE_PARAMS_RIGHT_BUTTON))
        if len(elems) == 1:
            self.click((By.XPATH, self._RULE_PARAMS_RIGHT_BUTTON))
        else:
            self.click((By.XPATH, f"{self._RULE_PARAMS_RIGHT_BUTTON}[2]"))

        self.wait_loading_done(self._LOADING_MASK)
        self.click(self._SELECT_ALL_UPPER)

        if frequency:
            self.input(self._INPUT_FREQUENCY, frequency)
            self.click(self._SET_TO_ALL)
        self.click(self._DOWNWARD_TO_LIST)
        self.wait_loading_done(self._LOADING_MASK)
        GLOBAL_VARS["iot_operation_records"].append("添加采集规则参数")
        self.click(self._CLOSE_RULE_PARAM_WINDOW)

    def import_module(self, file_path: str) -> None:
        """
        导入module
        :param file_path: 文件路径（需要是绝对路径）
        """
        self.click((By.XPATH, self._OVERVIEW_ITEMS_BUTTON.format("Module配置")))
        self.upload_file_by_selenium(self._IMPORT_MODULE, file_path)
        self.wait_loading_done(self._LOADING_MASK)
        self.click(self._CLOSE_MODULE_WINDOW_BUTTON)

    def switch_eqp_status(self, object_status):
        """
        机台状态切换
        :param object_status: 切换的状态：上线，下线
        :return:
        """
        if object_status not in ["上线", "下线"]:
            logger.warning(f"未知的按钮状态 '{object_status}'，请检查输入！本次执行跳过")
            return False

        # 当前目标状态按钮（如：点击“上线”则等“下线”按钮出现）
        object_elem = (By.XPATH, self._OVERVIEW_ITEMS_BUTTON.format(object_status))
        target_status = "下线" if object_status == "上线" else "上线"
        target_elem = (By.XPATH, self._OVERVIEW_ITEMS_BUTTON.format(target_status))

        if elem := self.get_element(object_elem, wait_type="visibility", raise_exception=False):
            try:
                elem.click()
                self.click(self._MSG_BOX_ENSURE_BUTTON)
                self.get_element(target_elem, wait_type="clickable")
                logger.info(f"机台{object_status}成功！")
                GLOBAL_VARS["iot_operation_records"].append(f"{object_status}机台")
                return True
            except Exception as e:
                logger.error(f"切换机台状态为【{object_status}】时发生异常：{e}")
                return False
        else:
            logger.warning(f"目标按钮【{object_status}】未出现，跳过切换")
            return False

    def switch_rule_status(self, rule_name: str, target_status: str) -> str or None:
        """
        启动或停止规则
        :param rule_name: 规则名称
        :param target_status: 目标状态："启动" 或 "停止"
        :return: 操作提示文本 或 None（失败）
        """
        valid_target_status = {"启动", "停止"}
        if target_status not in valid_target_status:
            logger.error(f"无效的目标状态: {target_status}，必须是 '启动' 或 '停止'")
            return None

        try:
            name_cell = (By.XPATH, f"{self._RULE_LIST}//tr[td[1]//span[text()='{rule_name}']]")
            row = self.table_helper.find_row_by_cell_text(name_cell)
            status_cell = self.table_helper.get_cell(row, 6)
            operation_cell = self.table_helper.get_cell(row, 8)

            funcs = operation_cell.find_elements(By.XPATH, "./div//i")
            status = status_cell.find_element(By.XPATH, "./div//span").text

            if not funcs:
                logger.error(f"无法获取 '{rule_name}' 的操作按钮，请检查 XPath 或界面状态！")
                return None

            # 当前状态与目标状态一致，跳过操作
            if (target_status == "启动" and status == "已启动") or \
               (target_status == "停止" and status in {"已停止", "未启用"}):
                logger.warning(f"规则【{rule_name}】当前已是【{status}】状态，跳过{target_status}操作")
                return None

            btn_index = {4: 1, 5: 2}.get(len(funcs))
            if not btn_index:
                logger.error(f"未知的按钮状态（按钮数量={len(funcs)}），请检查页面！")
                return None

            # 点击按钮执行操作
            operation_cell.find_element(By.XPATH, f"./div//i[{btn_index}]").click()

            if self.get_text(self._MSG_BOX_CONTENT, 1) == "规则 AUTO 的条件并没有在开始事件和结束事件中都进行配置，可能会造成规则采集超时，请确认是否仍然启动规则":
                self.click(self._MSG_BOX_ENSURE_BUTTON)
            self.wait_loading_done(self._LOADING_MASK)

            result_text = self.get_text(self._MSG_CONTENT, 30)
            logger.info(f"规则【{rule_name}】{target_status}完成，提示信息：{result_text}")
            GLOBAL_VARS["iot_operation_records"].append(f"{target_status}采集规则")
            return result_text

        except Exception as e:
            logger.exception(f"规则【{rule_name}】{target_status}操作异常：{e}")
            return None

    def performance_testing(self, performance_data) -> bool:
        """
        机台性能测试
        :param performance_data: 性能测试参数
        :return: bool
        """
        # 机台性能测试弹窗
        performance_window = "//div[contains(@aria-label, '机台性能测试')]"
        performance_testing_parameters_setting = performance_window + "//input[./ancestor::div[./preceding-sibling::div[./label[text()='{}']]]]"  # 设备端口、SV Count Begin、SV Count End、每组持续、间隔、Q2最大响应、采集频率设置
        page_testing_status = (By.XPATH, f"{performance_window}//div[@class='el-form-item__content']//span[@class='el-tag__content']")  # 测试状态
        bottom_button = performance_window + "//button[./span[text()='{}']]"  # 底部按钮（开始测试、停止测试、导出报告）
        close_window_button = (By.XPATH, f"{performance_window}//button[@aria-label='关闭此对话框']")  # 关闭机台性能测试弹窗

        for value in performance_data.values():
            if value in [None, '', [], {}, False]:
                logger.error(f"事件缺少必要的信息，请检查后重试！原始数据：{performance_data}")
                return False

        self.click((By.XPATH, self._OVERVIEW_ITEMS_BUTTON.format("机台性能测试")))
        self.wait_loading_done(self._LOADING_MASK)
        for key, value in performance_data.items():
            if key == "设备端口":
                self.click((By.XPATH, performance_testing_parameters_setting.format("设备端口")))
                self.click((By.XPATH, self._LISTBOX.format(value)))
            else:
                self.input((By.XPATH, performance_testing_parameters_setting.format(key)), value)

        GLOBAL_VARS["iot_operation_records"].append("保存性能测试配置")
        self.click((By.XPATH, bottom_button.format("开始测试")))
        GLOBAL_VARS["iot_operation_records"].append("开始性能测试")
        self.wait_loading_done(self._LOADING_MASK)

        time_count = 0
        flag = False
        while time_count<100:
            testing_status = self.get_text(page_testing_status)
            if testing_status == "测试中" or testing_status == "未测试":
                time_count += 1
                self.sleep(20)
            elif testing_status == "已测试":
                flag = True
                self.screenshot("case_data/images/output/performance_testing.png")
                break
            elif testing_status == "异常终止":
                flag = False
                break
            else:
                flag = False
                break

        self.click(close_window_button)
        return flag
