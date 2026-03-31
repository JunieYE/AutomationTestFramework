#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/2/28
# @function: 模型-Spec管理
# @version : V1
from loguru import logger
from selenium.webdriver.common.by import By
from config.global_vars import GLOBAL_VARS
from ui_pages.app_nav_page import NavigationBar
from ui_pages.app_offline_tasks import OffineTasks
from utils.table_helper import TableHelper

class ModelSPC(NavigationBar):

    def __init__(self, driver):
        # 通用变量
        self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-mask')]")
        self._VUE_LOADING_MASK = (By.XPATH,
                                  "//div[contains(@class, 'vxe-loading') and contains(@class, 'vxe-table--loading')]")
        # self._LOADING_MASK = (By.XPATH, "//div[contains(@class, 'el-loading-spinner')]")
        self._SELECT_LIST = "//ul[@class='el-scrollbar__view el-select-dropdown__list']//li//span[.='{}']"
        self._ALERT_CONTENT = (By.XPATH, "//p[@class='el-message__content']")
        self._COMMON_BUTTON = "//button[./span[contains(., '{}')]]"

        self._SEARCH_INPUT = (By.XPATH, "//input[@placeholder='请输入关键字']")
        self._AUTO_CALCULATE_SPC = (By.XPATH, "//i[@title='SPC自动计算']")  # SPC自动计算
        self._REFRESH_TREE = (By.XPATH, "//i[@title='刷新']")  # 刷新目录树
        self._IMPORT_MODEL_SPC = (By.XPATH, "//i[@title='导入']//input")  # 导入模型/SPC
        self._IMPORT_TYPE = "//span[@class='el-radio__label' and .='{}']/preceding-sibling::span//input"  # 选择导入类型
        self._START_IMPORT = (By.XPATH, "//button[.//span[.='开始导入']]")  # 开始导入
        self._EXPORT_MODEL_SPC = (By.XPATH, "//i[@title='导出']")  # 导出模型/SPC
        self._TREE_ITEMS = "//div[@class='menu-node' and ./div[@title='{}']]"
        self._RIGHT_MORE = f"{self._TREE_ITEMS}//div[@class='right-more']"  # 右侧...展开按钮

        # 模型/SPC记录列表操作区域
        self._RIGHT_CLICK_FUNCTION = "//ul[@class='vxe-context-menu--option-wrapper']//span[.='{}']"
        self._RECORD_ITEM = "//tbody//tr[.//span[contains(., '{}')]]"

        # SPC编辑页面
        self._SPC_STATICAL_PARAMS_LIST = "//div[@class='statical-params-list']"
        self._STATICAL_TAB_PARAMS = (By.XPATH, f"{self._SPC_STATICAL_PARAMS_LIST}//div[@id='tab-params']")
        self._STATICAL_TAB_ADSR = (By.XPATH, f"{self._SPC_STATICAL_PARAMS_LIST}//div[@id='tab-adsr']")
        self._LINK_EXTEND = f"({self._SPC_STATICAL_PARAMS_LIST}"+"//div[@class='link-extend']//span)[{}]"
        self._STATICAL_BUTTONS = f"//div[@class='statical-params-list']{self._COMMON_BUTTON}"

        # 离线任务页面
        self._TAB_IMPORT = (By.XPATH, "//div[@id='tab-import']")

        super().__init__(driver)
        self.click_page_item("模型-Spec管理")
        self.table_helper = TableHelper(self.driver)

    def import_model_spc(self, file_path, import_type):
        """
        导入模型/SPC
        :param file_path: 导入文件地址
        :param import_type: 导入类型，模型/SPC
        """
        self.upload_file_by_selenium(self._IMPORT_MODEL_SPC, file_path)
        self.click((By.XPATH, self._IMPORT_TYPE.format(import_type)))
        self.click(self._START_IMPORT)
        res = False
        if self.get_text(self._ALERT_CONTENT) == "导入任务创建成功，请在任务列表查看导入结果！":
            offline_tasks = OffineTasks(self.driver)
            res = offline_tasks.import_task_result()
            self.click_page_item("模型-Spec管理")
            self.click(self._REFRESH_TREE)
            self.sleep()
        GLOBAL_VARS["app_operation_records"].append("导入数据文件")
        return res

    def create_model(self, model_data):
        """
        创建MODEL
        :param model_data: MODEL数据
        """
        create_model = (By.XPATH, "//div[@role='tooltip' and @aria-hidden='false']//span[contains(., '新增模型')]")  # 新增模型
        input_model_item = "//tbody//tr[@rowid='{}']//td[2]"  # 填写模型基本信息
        select_eqp_id = "//div[@aria-label='机台号']//div[@data-value='{}']" # 选择机台号
        select_eqp_id_ensure = (By.XPATH, f"//div[@aria-label='机台号']{self._COMMON_BUTTON.format('确定')}")
        select_chamber = "//div[@aria-label='Chamber']//div[@data-value='{}']"    # 选择chamber
        select_chamber_ensure = (By.XPATH, f"//div[@aria-label='Chamber']{self._COMMON_BUTTON.format('确定')}")
        select_recipe_window = "//div[@aria-label='dialog' and @class='el-dialog wildcard-select']"   # 选择recipe
        select_recipe = (By.XPATH, f"{select_recipe_window}//input[@placeholder='请选择']")
        select_recipe_ensure = (By.XPATH, f"{select_recipe_window}{self._COMMON_BUTTON.format('确定')}")
        select_model_type = "//tbody//tr[@rowid='modelType']//td[2]//label[./span[contains(., '{}')]]"    # 选择模型类型
        create_ensure = (By.XPATH, self._COMMON_BUTTON.format('确认添加'))  # 确认添加

        self.select_object(model_data["分区"])
        self.hover((By.XPATH, self._RIGHT_MORE.format(model_data["机台类型"])))
        self.click(create_model)

        # 设置机台号
        self.click((By.XPATH, input_model_item.format("equipmentIdList")))
        for eqp_id in model_data["机台号"]:
            self.ctrl_click((By.XPATH, select_eqp_id.format(eqp_id)))
        self.click(select_eqp_id_ensure)

        # 设置chamber
        self.click((By.XPATH, input_model_item.format("chamberIdList")))
        for chamber_id in model_data["Chamber"]:
            self.ctrl_click((By.XPATH, select_chamber.format(chamber_id)))
        self.click(select_chamber_ensure)

        # 设置chamber别名
        self.click((By.XPATH, input_model_item.format("chamberAlias")))
        self.input((By.XPATH, input_model_item.format("chamberAlias") + "//input"), model_data["Chamber Alias"])

        # 设置recipe
        self.click((By.XPATH, input_model_item.format("recipeList")))
        self.click(select_recipe)
        self.click((By.XPATH, self._SELECT_LIST.format(model_data["Recipe"])))
        self.click(select_recipe_ensure)

        # 设置recipe别名
        self.click((By.XPATH, input_model_item.format("recipeAlias")))
        self.input((By.XPATH, f"{input_model_item.format('recipeAlias')}//input"), model_data["Recipe Alias"])

        # 选择模型类型
        self.click((By.XPATH, input_model_item.format("modelType")))
        self.click((By.XPATH, select_model_type.format(model_data["模型类型"])))

        self.click(create_ensure)
        self.get_text(self._ALERT_CONTENT)
        GLOBAL_VARS["app_operation_records"].append("创建模型")

    def modeling(self, modeling_data):
        """
        模型建模
        :param modeling_data: 建模数据
        :return:
        """
        ret_list = []
        goto_modeling = (By.XPATH, self._COMMON_BUTTON.format("去建模"))  # 去建模

        self.click(goto_modeling)

        for window_data in modeling_data["窗口信息"]:
            ret_list.append(self._add_window(window_data))

            if window_data.get("窗口参数"):
                self._add_window_param(window_data["窗口参数"])

        logger.info(ret_list)
        return ret_list

    def _add_window(self, window_data):
        """
        添加模型窗口
        :param window_data: 窗口数据
        """
        window_list = "//div[@title='{}']"  # 窗口列表
        window_operation = "//i[@title='{}']"  # 增加点位窗口、增加时间窗口、增加逻辑窗口、增加自定义统计参数、查看全部统计参数

        # 逻辑窗口设置区域
        trigger_time_input = "(//div[@class='logic-window']//div[@class='mt10']//input[@type='text'])[{}]"  # 开始/结束条件第几次触发
        is_cycle_checkbox = (By.XPATH, "//div[@class='logic-window']//div[@class='mt10']//label[contains(@class, 'ml20')]")  # 循环窗口
        condition_region = "(//div[@class='logic-window']//div[contains(@class, 'logic-expression-condition')])[{}]"  # 1/2
        click_param = f"{condition_region}//span[@class='param-span']"  # 点击展开参数列表
        choose_param = "//div[@x-placement='bottom-start']//li[@title='{}']"  # 选择参数
        click_compare = f"{condition_region}//span[@class='compare-span']"  # 点击展开比较符号
        choose_compare = "//div[@x-placement='bottom-start']//li[./span[.='{}']]"  # 选择比较符号
        click_compare_number = f"{condition_region}//span[@class='number-span']"  # 点击比较值
        input_compare_number = f"{condition_region}//div[@class='number-value-input']//input"  # 输入比较值
        logic_window_ensure = (By.XPATH, f"//div[@class='logic-window']{self._COMMON_BUTTON.format('确定')}")

        # 点位窗口设置区域
        point_window = "(//div[@class='point-window']//div[@role='radiogroup'])"
        point_start_with = point_window + "[1]//span[@class='el-radio__label']//span[contains(., '{}')]"  # 开始于
        point_start_input = (By.XPATH, f"{point_window}[1]//label[contains(@class, 'is-checked')]//input[@type='text']")  # 开始于输入
        point_end_with = point_window + "[2]//span[@class='el-radio__label']//span[contains(., '{}')]"  # 结束于
        point_end_input = (By.XPATH, f"{point_window}[2]//label[contains(@class, 'is-checked')]//input[@type='text']")  # 结束于输入
        point_window_ensure = (By.XPATH, f"//div[@class='point-window']{self._COMMON_BUTTON.format('确定')}")

        # 时间窗口设置区域
        time_window = "(//div[@class='time-window']//div[@role='radiogroup'])"
        time_start_with = time_window + "[1]//span[@class='el-radio__label']//span[contains(., '{}')]"  # 开始于
        time_start_input = (By.XPATH, f"{time_window}[1]//label[contains(@class, 'is-checked')]//input[@type='text']")  # 开始于输入
        time_end_with = time_window + "[2]//span[@class='el-radio__label']//span[contains(., '{}')]"  # 结束于
        time_end_input = (By.XPATH, f"{time_window}[2]//label[contains(@class, 'is-checked')]//input[@type='text']")  # 结束于输入
        time_window_ensure = (By.XPATH, f"//div[@class='time-window']{self._COMMON_BUTTON.format('确定')}")

        self.click((By.XPATH, window_list.format(window_data["父节点"])))

        if window_type := window_data.get("窗口类型"):
            self.click((By.XPATH, window_operation.format(f"增加{window_type}")))
            self.wait_loading_done(self._VUE_LOADING_MASK)

            if window_type == "逻辑窗口":
                for i, key in enumerate(["开始条件", "结束条件"]):
                    index = i + 1

                    self.click((By.XPATH, trigger_time_input.format(index)))
                    self.click((By.XPATH, f"({self._SELECT_LIST.format(window_data[key]['第几次触发'])})[2]"))

                    self.click((By.XPATH, click_param.format(index)))
                    self.click((By.XPATH, choose_param.format(window_data[key]["参数"])))

                    self.click((By.XPATH, click_compare.format(index)))
                    self.click((By.XPATH, choose_compare.format(window_data[key]["比较符"])))

                    self.click((By.XPATH, click_compare_number.format(index)))
                    input_element = self.get_element((By.XPATH, input_compare_number.format(index)))
                    self.js_input(input_element, window_data[key]["比较值"])

                    if window_data[key].get("循环窗口"):
                        self.click(is_cycle_checkbox)
                self.click(logic_window_ensure)

            elif window_type == "点位窗口":
                self.click((By.XPATH, point_start_with.format(window_data['开始于'][:5])))
                self.input(point_start_input, window_data["开始于"][5:-2])

                self.click((By.XPATH, point_end_with.format(window_data['结束于'][:5])))
                self.input(point_end_input, window_data["结束于"][5:-2])

                self.click(point_window_ensure)
            elif window_type == "时间窗口":
                self.click((By.XPATH, time_start_with.format(window_data['开始于'][:5])))
                self.input(time_start_input, window_data["开始于"][5:-1])

                self.click((By.XPATH, time_end_with.format(window_data['结束于'][:5])))
                self.input(time_end_input, window_data["结束于"][5:-1])

                self.click(time_window_ensure)
            else:
                return f"未知的窗口类型: {window_type}，请检查用例设置。"

            res_text = self.get_text(self._ALERT_CONTENT)
            GLOBAL_VARS["app_operation_records"].append("保存模型窗口配置")
            GLOBAL_VARS["app_operation_records"].append("更新模型窗口配置")
            return res_text
        else:
            return "窗口保存成功"

    def _add_window_param(self, param_list):
        """
        添加窗口统计参数
        :param param_list: 统计参数列表
        """
        button_status = True
        set_statistic_param_button = (By.XPATH, f"//div[@class='statistics-list']{self._COMMON_BUTTON.format('关联统计参数')}")
        select_statistic_param = "//div[@class='vxe-list--virtual-wrapper']//div[@data-value='{}$@${}']//span"  # 勾选统计参数
        apply = (By.XPATH, f"//div[@class='statistics-list']{self._COMMON_BUTTON.format('应用')}")  # 应用

        self.click(set_statistic_param_button)
        self.sleep(2)

        scrollable_div = self.get_element((By.XPATH, "//div[@class='vxe-list--virtual-wrapper']"))
        c_height = self.execute_js("return arguments[0].clientHeight", scrollable_div)
        for param in param_list:
            param_item = param.replace(")", "").split("(")
            target_xpath = (By.XPATH, select_statistic_param.format(param_item[0], param_item[1]))
            target_row = self.get_element(target_xpath, raise_exception=False)

            while not target_row:
                s_height = self.execute_js("return arguments[0].scrollHeight", scrollable_div)
                s_top = self.execute_js("return arguments[0].scrollTop", scrollable_div)
                self.execute_js(f"arguments[0].scrollTop += {c_height};", scrollable_div)
                target_row = self.get_element(target_xpath, raise_exception=False)

                if s_top + c_height >= s_height:
                    break

            if target_row:
                self.click(target_xpath)
            else:
                logger.warning(f"未找到统计参数【{param}】！")

            # 还原到列表顶部
            self.execute_js("arguments[0].scrollTop = 0;", scrollable_div)

        self.click(apply)
        while button_status:
            button_status = self.get_element_attribute(set_statistic_param_button, "disabled")
        GLOBAL_VARS["app_operation_records"].append("保存模型窗口统计参数配置列表")

    def create_spc(self, spc_data):
        """
        创建SPC
        :param spc_data: SPC数据
        """
        create_spc = (By.XPATH, "//div[@role='tooltip' and @aria-hidden='false']//span[contains(., '新增SPC')]")  # 新增SPC
        input_spc_name = (By.XPATH, "//div[@aria-label='新增SPC']//input")
        create_spc_ensure = (By.XPATH, f"//div[@aria-label='新增SPC']{self._COMMON_BUTTON.format('确定')}")

        self.select_object(spc_data["分区"])
        self.select_object(spc_data["机台类型"])
        self.hover((By.XPATH, self._RIGHT_MORE.format(spc_data["模型名称"])))
        self.click(create_spc)

        self.input(input_spc_name, spc_data["SPC名称"])
        self.click(create_spc_ensure)
        self.wait_loading_done(self._VUE_LOADING_MASK)
        GLOBAL_VARS["app_operation_records"].append("保存SPC信息")

    def edit_spc(self, spc_data):
        """
        编辑SPC
        :param spc_data: SPC数据
        :return:
        """

        def process_rule_list(data_list, tab, config_fn, is_even=False):
            """
            通用配置方法
            :param data_list: 待配置的数据列表
            :param tab: tab元素，先点击进入
            :param config_fn: 对应的配置函数（算法 or weco）
            :param is_even: 是否使用偶数索引（True：2,4,6；False：1,3,5）
            """
            if not data_list:
                return

            self.click(tab)
            for index, item in enumerate(data_list, start=1):
                link_index = index * 2 if is_even else (index * 2) - 1
                xpath = self._LINK_EXTEND.format(link_index)
                config_fn(xpath, item)

        button_status = True
        save = (By.XPATH, self._STATICAL_BUTTONS.format("保存"))

        # 统计参数
        statistical_algorithm = spc_data.get("统计参数算法")
        statistical_weco = spc_data.get("统计参数WECO")
        process_rule_list(statistical_algorithm, self._STATICAL_TAB_PARAMS, self._configure_spc_figure, is_even=False)
        process_rule_list(statistical_weco, self._STATICAL_TAB_PARAMS, self._configure_spc_weco, is_even=True)

        # ADSR参数
        adsr_algorithm = spc_data.get("ADSR参数算法")
        adsr_weco = spc_data.get("ADSR参数WECO")
        process_rule_list(adsr_algorithm, self._STATICAL_TAB_ADSR, self._configure_spc_figure, is_even=False)
        process_rule_list(adsr_weco, self._STATICAL_TAB_ADSR, self._configure_spc_weco, is_even=True)

        if statistical_algorithm or statistical_weco:
            self._calculate_spc("limit")

        if adsr_algorithm or adsr_weco:
            self._calculate_spc("adsr")

        self.click(save)
        while button_status:
            button_status = self.get_element_attribute(save, "disabled")
        GLOBAL_VARS["app_operation_records"].append("保存SPC所有配置信息")
        return self.get_text(self._ALERT_CONTENT)

    def _configure_spc_figure(self, link_extend_locator, figure_settings):
        """配置SPC算法通用方法"""
        figure_window = "//div[@aria-label='算法设置']"
        figure_type = figure_window + "//div[@role='radiogroup']//span[contains(., '{}')]"
        select_figure_method = (By.XPATH, f"{figure_window}//input[@placeholder='请选择']")
        figure_input_item = figure_window + "//input[@aria-label='{}：']"  # 最小样本数、最大异常点、Sigma USL、Sigma LSL、Sigma UML、Sigma LML、Sigma UCL、Sigma LCL、N、ML比率、SL比率等
        figure_window_ensure = (By.XPATH, f"{figure_window}{self._COMMON_BUTTON.format('确定')}")

        self.click((By.XPATH, link_extend_locator))
        self.click((By.XPATH, figure_type.format(figure_settings["算法设置"])))
        self.click(select_figure_method)
        self.click((By.XPATH, self._SELECT_LIST.format(figure_settings["计算方法"])))

        for key, value in figure_settings.items():
            if key in ["算法设置", "计算方法"]:
                continue
            self.input((By.XPATH, figure_input_item.format(key)), value)

        self.click(figure_window_ensure)

    def _configure_spc_weco(self, link_extend_locator, rule_settings):
        """配置WECO规则通用方法"""
        weco_window = "//div[@aria-label='WECO配置']"
        close_window = (By.XPATH, f"{weco_window}//button[@aria-label='Close']")
        select_weco_type = (By.XPATH, f"{weco_window}//div[./label[@for='wecoType']]//input")
        click_ocap_action = weco_window + "//div[./label[text()='OCAP触发：']]//div[.='{}']"
        select_ocap_action = weco_window + "//div[./label[text()='OCAP触发：']]//div[@aria-label='checkbox-group']//div[@class='flex-align-center' and .//label[./span[contains(., '{}')]]]"
        select_reciver = "//div[@aria-label='选择报警接收人']//div[@data-value='{}']"
        move_to_right = (By.XPATH,
                         "//div[@aria-label='选择报警接收人']//div[@class='operation-container']//button[contains(@class, 'next')]")
        reciver_ensure_button = (By.XPATH, f"//div[@aria-label='选择报警接收人']{self._COMMON_BUTTON.format('确定')}")

        self.click((By.XPATH, link_extend_locator))
        self.click((By.XPATH, f"{weco_window}{self._COMMON_BUTTON.format('增加规则')}"))
        self.click(select_weco_type)
        self.click((By.XPATH, self._SELECT_LIST.format(rule_settings["类型"])))

        for key, value in rule_settings["OCAP触发"].items():
            if key in ["邮件", "企业微信"]:
                self.click((By.XPATH, f"{select_ocap_action.format(key)}//label"))
                self.click((By.XPATH, f"{select_ocap_action.format(key)}//button"))
                for reciver in value:
                    locator = (By.XPATH, select_reciver.format(reciver))
                    ele = self.get_element(locator)
                    self.execute_js("arguments[0].scrollIntoView({block: 'center'});", ele)
                    self.ctrl_click(locator)
                self.click(move_to_right)
                self.click(reciver_ensure_button)
            else:
                for hold_action in value:
                    self.ctrl_click((By.XPATH, click_ocap_action.format(hold_action)))

        self.click((By.XPATH, f"{weco_window}{self._COMMON_BUTTON.format('应用规则')}"))
        self.click((By.XPATH, f"//div[@aria-label='提示']{self._COMMON_BUTTON.format('确定')}"))
        self.click(close_window)

    def _calculate_spc(self, calculation_type):
        button_status = True
        select_samples_window = "//div[@aria-label='选择采样数据']"
        search = (By.XPATH, f"{select_samples_window}{self._COMMON_BUTTON.format('查询')}")
        move_params = (By.XPATH, f"{select_samples_window}//div[@class='move-button']")
        select_samples_window_ensure = (By.XPATH, f"{select_samples_window}//div[contains(@class, 'flex-between')]{self._COMMON_BUTTON.format('确定')}")
        sample_list = (By.XPATH, "//div[@class='table-container']//div[@class='vxe-table--body-wrapper body--wrapper']//tbody//tr")
        select_all_params = "//div[@class='brush-table']//div[@class='vxe-table--{}-wrapper']//span[@title='全选/取消']"
        apply = (By.XPATH, self._STATICAL_BUTTONS.format("应用"))

        type_map = {
            "limit": (self._STATICAL_TAB_PARAMS, "计算上下限", (By.XPATH, select_all_params.format("fixed"))),
            "adsr": (self._STATICAL_TAB_ADSR, "计算包络线", (By.XPATH, select_all_params.format("main")))
        }.get(calculation_type)

        self.click(type_map[0])
        self.sleep()
        self.click(type_map[2])
        self.click((By.XPATH, self._STATICAL_BUTTONS.format(type_map[1])))
        if len(self.get_elements(sample_list)) < 5:
            self.wait_loading_done(self._VUE_LOADING_MASK)
            self.click(search)

            while button_status:
                button_status = self.get_element_attribute(search, "disabled")
            button_status = True

            self.click(move_params)
            self.click(select_samples_window_ensure)

        alert_msg = self.get_text(self._ALERT_CONTENT)
        if alert_msg == "上下限计算任务创建失败！":
            logger.error("上下限计算任务创建失败！请排查原因，本次计算任务退出。")
            return False
        else:
            while alert_msg != "计算完成，若无法显示计算结果，请前往离线任务查看原因。":
                alert_msg = self.get_text(self._ALERT_CONTENT)

        self.click(apply)
        while button_status:
            button_status = self.get_element_attribute(apply, "disabled")
            self.wait_loading_done((By.XPATH, "//p[@class='el-message__content' and contains(., '应用成功')]"))

        return True

    def search(self, keyword: str) -> None:
        """
        搜索分区/分组/模型/SPC
        :param keyword: 搜索的关键词
        """
        self.input(self._SEARCH_INPUT, keyword)

    def select_object(self, obj_name: str) -> None:
        """
        点击分区/分组/模型/SPC
        :param obj_name: 对象名
        """
        self.click((By.XPATH, self._TREE_ITEMS.format(obj_name)))
        self.sleep(2)

    def switch_spc_tab(self, tab_name):
        """
        切换SPC TAB
        :param tab_name: tab类型（default、SPC分支、MSPC）
        """
        tab_default = (By.XPATH, "//div[@id='tab-default']")
        tab_branch = (By.XPATH, "//div[@id='tab-branch']")
        tab_mspc = (By.XPATH, "//div[@id='tab-mspc']")

        if tab_name == "default":
            self.click(tab_default)
        elif tab_name == "SPC分支":
            self.click(tab_branch)
        elif tab_name == "MSPC":
            self.click(tab_mspc)

    def click_edit_button(self, button_col, version="草稿-1.0"):
        """
        点击<编辑>按钮
        :param button_col: 按钮所在列
        :param version: 模型/SPC版本
        """
        name_cell = (By.XPATH, self._RECORD_ITEM.format(version))
        operation_cell = self.table_helper.get_cell_from_table(name_cell, button_col)
        operation_cell.find_element(By.XPATH, "//span[contains(., '编辑')]").click()
        self.wait_loading_done(self._VUE_LOADING_MASK)

    def publish_record(self, record_type, version="草稿-1.0"):
        """
        发布
        :param record_type: record类型（模型/SPC）
        :param version: 模型/SPC版本
        """
        name_cell = (By.XPATH, self._RECORD_ITEM.format(version))
        self.right_click(name_cell)
        self.click((By.XPATH, self._RIGHT_CLICK_FUNCTION.format("提交发布")))
        self.click((By.XPATH, f"//div[@aria-label='提示']{self._COMMON_BUTTON.format('确定')}"))
        res_text = self.get_text(self._ALERT_CONTENT)
        self.wait_element_disappear(self._ALERT_CONTENT)
        if record_type == "模型":
            GLOBAL_VARS["app_operation_records"].append("切换模型状态")
        elif record_type == "SPC":
            GLOBAL_VARS["app_operation_records"].append("更新SPC状态")
        return res_text

    def unpublish_record(self, record_type, version="草稿-1.0"):
        """
        取消发布
        :param record_type: record类型（模型/SPC）
        :param version: 模型/SPC版本
        """
        name_cell = (By.XPATH, self._RECORD_ITEM.format(version))
        self.right_click(name_cell)
        self.click((By.XPATH, self._RIGHT_CLICK_FUNCTION.format("取消发布")))
        self.click((By.XPATH, f"//div[@aria-label='提示']{self._COMMON_BUTTON.format('确定')}"))
        res_text = self.get_text(self._ALERT_CONTENT)
        self.wait_element_disappear(self._ALERT_CONTENT)
        if record_type == "模型":
            GLOBAL_VARS["app_operation_records"].append("切换模型状态")
        elif record_type == "SPC":
            GLOBAL_VARS["app_operation_records"].append("更新SPC状态")
        return res_text
