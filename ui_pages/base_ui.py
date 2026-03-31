#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/2/20
# @function: UI自动化基础操作封装
# @version : V1
import allure
import time
import pyautogui
import base64
from loguru import logger
from selenium.common.exceptions import NoSuchElementException, TimeoutException, MoveTargetOutOfBoundsException, WebDriverException
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver import ActionChains, Keys
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.remote.webelement import WebElement


class BaseUI:
    """
    UI自动化基础操作封装
    """

    def __init__(self, driver):
        self.driver = driver

    @allure.step("____访问 - {url}")
    def open(self, url) -> None:
        """打开网页"""
        self.driver.get(url)

    @allure.step("____刷新页面")
    def refresh(self) -> None:
        """刷新网页"""
        self.driver.refresh()

    def _wait_for_element(self, locator: tuple, timeout: int = 10, wait_type: str = "presence", poll_frequency: float = 0.5, raise_exception: bool = False):
        """
        通用的等待元素方法
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待超时时间，默认10秒
        :param wait_type: 等待条件类型，可选："presence"（存在）、"visibility"（可见）、"clickable"（可点击）
        :param poll_frequency: 轮询间隔时间（秒），默认0.5秒
        :return: 返回定位的元素
        """
        wait_conditions = {
            "presence": ec.presence_of_element_located,
            "visibility": ec.visibility_of_element_located,
            "clickable": ec.element_to_be_clickable
        }
        if wait_type not in wait_conditions:
            valid_types = ", ".join(wait_conditions.keys())
            raise ValueError(f"无效的wait_type参数。有效值为：{valid_types}")
        try:
            logger.info(f"尝试定位元素：{locator} (等待类型：{wait_type}，超时：{timeout}s)")
            wait = WebDriverWait(self.driver, timeout, poll_frequency=poll_frequency)
            elem = wait.until(wait_conditions[wait_type](locator))   # type: ignore
            logger.info(f"定位成功 - {locator}: {elem}")
            return elem
        except TimeoutException:
            error_msg = f"定位超时 - {locator}，在 {timeout} 秒内未找到元素（等待类型：{wait_type}）"
            logger.error(error_msg)
            if raise_exception:
                raise NoSuchElementException(error_msg)
            return None
        except Exception as e:
            logger.error(f"定位元素时发生未知错误 - {locator}，错误详情：{e}")
            if raise_exception:
                raise e
            return None

    def click(self, locator: tuple, timeout: int = 10, wait_type: str = "presence") -> None:
        """
        鼠标点击，当元素不可点击的时候，使用强制点击
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待超时时间，默认10秒
        :param wait_type: 等待条件类型，可选："presence"（存在）、"visibility"（可见）、"clickable"（可点击）
        """
        try:
            logger.info(f"____点击 - {locator}...")
            elem = self._wait_for_element(locator, timeout, wait_type)
            if elem is None:
                elem = self._wait_for_element(locator, timeout, wait_type="clickable")   # type: ignore
            try:
                elem.click()
                logger.info(f"成功点击元素：{locator}")

            except WebDriverException:
                logger.warning(f"普通点击失败，尝试使用 JavaScript 点击：{locator}")
                self.driver.execute_script("arguments[0].click()", elem)
                logger.info(f"使用 JavaScript 成功点击元素：{locator}")

        except TimeoutException:
            logger.error(f"超时：等待点击元素 {locator} 失败")
            raise TimeoutException(f"超时未找到可点击的元素，定位方式：{locator[0]}，表达式：{locator[1]}")

        except Exception as e:
            logger.error(f"点击元素 {locator} 时发生错误：{e}")
            raise e

    def double_click(self, locator: tuple, timeout: int = 10) -> None:
        """
        鼠标双击
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待超时时间，默认10秒
        """
        try:
            # 等待元素可见并可点击
            elem = self._wait_for_element(locator, timeout, "clickable")
            logger.info(f"鼠标双击 - {locator}")

            # 执行双击操作
            action = ActionChains(self.driver)
            action.double_click(elem).perform()

        except TimeoutException:
            logger.error(f"鼠标双击失败，元素 {locator} 在 {timeout} 秒内未找到或不可点击。")
            raise

        except Exception as e:
            logger.error(f"鼠标双击元素 {locator} 时发生异常：{e}")
            raise

    def ctrl_click(self, locator: tuple, timeout: int = 10) -> None:
        """
        Ctrl多选
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待超时时间，默认10秒
        """
        try:
            elem = self._wait_for_element(locator, timeout, "clickable")
            logger.info(f"多选（Ctrl+鼠标左键） - {locator}")

            action = ActionChains(self.driver)
            action.key_down(Keys.CONTROL).click(elem).key_up(Keys.CONTROL).perform()

        except TimeoutException:
            logger.error(f"鼠标多选失败，元素 {locator} 在 {timeout} 秒内未找到或不可点击。")
            raise
        except Exception as e:
            logger.error(f"鼠标多选元素 {locator} 时发生异常：{e}")
            raise e

    def hover(self, locator: tuple, timeout: int = 10) -> None:
        """
        鼠标悬停
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待超时时间，默认10秒
        """
        try:
            logger.info(f"尝试鼠标悬停在元素 - {locator}")
            elem = self._wait_for_element(locator, timeout, "presence")

            # 执行悬停操作
            action = ActionChains(self.driver)
            action.move_to_element(elem).perform()
            logger.info(f"成功悬停在元素 - {locator}")

        except TimeoutException:
            logger.error(f"超时：无法定位到悬停目标元素 {locator}")
            raise

        except MoveTargetOutOfBoundsException:
            logger.error(f"悬停失败，目标元素 {locator} 超出视窗范围")
            raise

        except Exception as e:
            logger.error(f"鼠标悬停在元素 {locator} 时发生未知错误：{e}")
            raise

    def right_click(self, locator: tuple, timeout: int = 10) -> None:
        """
        鼠标右键
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待超时时间，默认10秒
        """
        try:
            logger.info(f"尝试右键点击元素 - {locator}")
            # 显式等待元素变为可点击
            elem = self._wait_for_element(locator, timeout, "clickable")
            # 执行右键点击操作
            action = ActionChains(self.driver)
            action.context_click(elem).perform()
            logger.info(f"右键点击成功 - {locator}")

        except TimeoutException:
            logger.error(f"右键点击失败，元素未在 {timeout} 秒内变为可点击 - {locator}")
            raise

        except Exception as e:
            logger.error(f"右键点击时发生未知错误 - {locator}，错误详情：{e}")
            raise

    def input(self, locator: tuple, text) -> None:
        """
        输入内容
        :param locator: 元素（定位方式，定位表达式）
        :param text: 输入的内容
        """
        logger.info(f"输入 - {text} 元素定位 - {locator}")
        elem = self._wait_for_element(locator, raise_exception=True)
        elem.clear()  # 清空输入框中的文本内容
        elem.send_keys(text)
        # elem.send_keys(Keys.TAB)
        self.sleep()

    def js_input(self, element, value):
        """
        强制输入，触发所有必要的表单事件
        :param element: 输入元素
        :param value: 输入值
        :return:
        """
        # 1. 使用JavaScript设置值
        self.execute_js(f"arguments[0].value='{value}';", element)
        # 2. 触发input事件（值变更）
        self.execute_js("""const inputEvent = new Event('input', {bubbles: true});arguments[0].dispatchEvent(inputEvent);""", element)
        # 3. 触发change事件（值确认变更）
        self.execute_js("""const changeEvent = new Event('change', {bubbles: true});arguments[0].dispatchEvent(changeEvent);""", element)
        # 4. 触发blur事件（失焦）
        self.execute_js("arguments[0].blur();", element)

    def sleep(self, seconds=1) -> None:
        """
        强制暂停
        :param seconds: 秒数 默认值为1秒
        """
        logger.info(f"强制等待{seconds}秒")
        time.sleep(seconds)

    def get_current_url(self) -> str:
        """
        获取当前页面路由
        """
        url = self.driver.current_url
        logger.info(f"获取当前页面的路由：{url}")
        return url

    def get_page_title(self) -> str:
        """
        获取网页标题
        """
        page_title = self.driver.title
        logger.info(f"获取当前页面的网页标题：{page_title}")
        return page_title

    def switch_to_frame(self, reference=None, timeout=10, poll=0.2, raise_exception: bool = False):
        """
        iframe切换
        :param reference: 可以是id, name,索引或者元素定位（元祖）
        :param timeout: 等待超时时间，默认10秒
        :param poll: 循环去查询的间隔时间
        :param raise_exception: 找不到元素时是否抛出异常
        """
        logger.info(f"iframe切换- {reference}")
        if not reference:
            return self.driver.switch_to.default_content()

        try:
            return WebDriverWait(self.driver, timeout, poll).until(
                ec.frame_to_be_available_and_switch_to_it(reference)
            )
        except TimeoutException as e:
            logger.error(f"等待超时 - frame切换超时，超时时间：{timeout} 秒")
            if raise_exception:
                raise e
            return None

    def switch_new_window(self):
        """切换到新窗口"""
        logger.info("切换到新窗口")
        # 获取所有的窗口
        windows = self.driver.window_handles
        if len(windows) >= 2:
            # 切换窗口
            self.driver.switch_to.window(self.driver.window_handles[-1])
        return self

    def new_open_window(self, url) -> None:
        """
        打开一个新窗口
        :param url: 新窗口路由
        """
        logger.info(f"打开一个新的窗口 - {url}")
        # 获取所有的窗口
        start_window = self.driver.window_handles
        # 打开新窗口
        js = f"window.open('{url}')"
        self.driver.execute_script(js)
        # 等待新窗口出现，进行切换
        WebDriverWait(self.driver, 5, 0.5).until(
            ec.new_window_is_opened(start_window)
        )
        # 切换窗口
        self.driver.switch_to.window(self.driver.window_handles[-1])

    def get_element(self, locator: tuple, timeout=10, wait_type: str = "presence", poll_frequency: float = 0.5, raise_exception: bool = True) -> WebElement or None:
        """
        定位元素
        :param locator:  元素定位（定位方式，定位表达式）
        :param timeout: 等待超时时间，默认10秒
        :param wait_type: 等待条件类型，可选："presence"（存在）、"visibility"（可见）、"clickable"（可点击）
        :param poll_frequency: 轮询间隔时间（秒），默认0.5秒
        :param raise_exception: 找不到元素时是否抛出异常
        :return: 返回定位的元素, 如果没有找到, 则抛出异常或返回None
        """
        elem = self._wait_for_element(locator, timeout, wait_type, poll_frequency, raise_exception)
        return elem

    def wait_element_disappear(self, locator: tuple, timeout=10):
        """
        等待元素消失
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待超时时间，默认10秒
        :return:
        """
        try:
            WebDriverWait(self.driver, timeout).until_not(ec.visibility_of_element_located(locator))   # type: ignore
            logger.info("元素已消失，可以进行下一步操作")

        except TimeoutException:
            logger.warning("等待元素消失超时，可能元素仍然存在或未正确识别")

    def get_elements(self, locator) -> list:
        """
        查找元素们
        :param locator: 元素（定位方式，定位表达式）
        :return: 元素列表
        """
        element_list = self.driver.find_elements(*locator)
        logger.info(f"获取所有的元素 - {locator}- 成功：{element_list}")
        return element_list

    def wait_loading_done(self, locator: tuple, timeout=10) -> bool:
        """
        检测并等待加载圈消失
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待超时时间，默认10秒
        """
        try:
            # 等待加载圈出现（如果瞬间消失，可能会直接跳过）
            WebDriverWait(self.driver, timeout).until(
                ec.presence_of_element_located(locator)   # type: ignore
            )
            logger.info("检测到加载圈，等待消失...")

        except TimeoutException:
            logger.info("未检测到加载圈")
            return True

        try:
            # 等待加载圈消失
            WebDriverWait(self.driver, timeout).until_not(
                ec.presence_of_element_located(locator)   # type: ignore
            )
            logger.info("加载圈已消失，页面加载完成")
            return True

        except TimeoutException:
            logger.warning("等待加载圈消失超时，可能页面仍在加载或加载圈未正确识别")
            return False

    def get_element_attribute(self, locator: tuple, attr_name: str, raise_exception: bool = True) -> str or None:
        """
        获取元素属性值
        :param locator: 元素（定位方式，定位表达式）
        :param attr_name: 元素属性名称
        :param raise_exception: 找不到元素时是否抛出异常
        :return: 元素属性值
        """
        try:
            elem = self._wait_for_element(locator, raise_exception=raise_exception)
            res = elem.get_attribute(attr_name)
            logger.info(f"获取元素属性值 - {locator}  - {attr_name}， 值={res}")
            return res
        except Exception as e:
            logger.error(f"页面定位元素:{locator}定位失败, 错误信息：{e}")
            if raise_exception:
                raise e
            return None

    def url_matches(self, url, timeout=10) -> None:
        """
        等待页面的请求的路径匹配
        :param url: 期望的url路径
        :param timeout: 超时时间 默认10s
        :return:
        """
        try:
            WebDriverWait(self.driver, timeout).until(ec.url_matches(url))
            logger.info(f"页面路径:{self.driver.current_url}, 匹配路径:{url}")
        except Exception as e:
            logger.error(f"页面路径:{self.driver.current_url}, 匹配路径:{url}")
            raise e

    def get_text(self, locator: tuple, timeout=10) -> str or None:
        """
        获取元素的文本值
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待元素可见的超时时间
        :return: 元素的文本
        """
        try:
            # 先等待元素可见
            elem = self._wait_for_element(locator, timeout, "visibility", raise_exception=False)
            value = elem.text  # 直接从已等待的元素获取文本
            logger.info(f"获取元素文本值 - {locator}， 值：{value}")
            return value

        except AttributeError as e:
            logger.error(f"元素未找到：{e}")
            return None

    def get_all_elements_text(self, locator: tuple, timeout=10) -> list:
        """
        获取所有元素的文本值
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 等待元素可见的超时时间
        :return: 元素的文本
        """
        try:
            elems = WebDriverWait(self.driver, timeout).until(
                ec.presence_of_all_elements_located(locator)   # type: ignore
            )
            res = [elem.text for elem in elems]
            logger.info(f"获取所有元素文本值  - {locator}， 值：{res}")
            return res

        except TimeoutException:
            logger.error(f"页面定位元素:{locator}超时({timeout}秒)")
            return []

    def screenshot(self, file_path) -> None:
        """
        截图并显示在报告中
        :param file_path: 文件保存的目录截图文件名
        :return:
        """
        logger.info(f"截图 - {file_path}")
        self.driver.save_screenshot(file_path)
        with allure.step("点击查看截图"):
            allure.attach.file(source=file_path, attachment_type=allure.attachment_type.PNG)

    def capture_full_screenshot(self, file_path, width, height) -> None:
        """
        截图
        :param file_path: 文件保存的目录截图文件名
        :param width: 截图宽度
        :param height: 截图高度
        """
        logger.info(f"截图 - {file_path}")
        if width is not None and height is not None:
            # 调用 DevTools Protocol 截图接口
            self.driver.execute_script("document.body.style.overflow = 'hidden';")
            # 强制设置 Device Pixel Ratio，这一步是为了统一自动截图与手动截图的分辨率，使图像对比结果更准确
            self.driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
                "width": width,
                "height": height + 23,
                "deviceScaleFactor": 1,  # 设置设备像素比为1
                "mobile": False
            })
            screenshot = self.driver.execute_cdp_cmd("Page.captureScreenshot", {"format": "png"})
            # 截图是 base64 编码的，解码保存为图片
            screenshot_data = base64.b64decode(screenshot['data'])
            with open(file_path, "wb") as file:
                file.write(screenshot_data)
        else:
            self.driver.save_screenshot(file_path)

    def execute_js(self, js, *args):
        """
        执行javascript脚本
        js: 元组形式参数
        """
        try:
            res = self.driver.execute_script(js, *args)
            self.sleep()
            logger.info(f"执行js脚本成功:{js}，参数：{args}")
            return res
        except Exception as e:
            logger.error(f"执行js脚本失败:{js}，参数：{args}, 报错：{e}")
            raise e

    def upload_file_by_selenium(self, locator: tuple, file: str) -> None:
        """
        selenium直接上传文件
        要求：上传文件功能的html类型为input，例如：<input type="file" name="upload">，可以直接使用selenium中的元素定位+send_keys()方法，括号内传入文件路径
        :param locator: 元素（定位方式，定位表达式）
        :param file: 文件绝对路径, 支持传字符串
        """
        logger.info(f"使用selenium传文件 - 定位：{locator} - 文件：{file}")
        elem = self._wait_for_element(locator, raise_exception=True)
        elem.send_keys(file)
        self.sleep()

    def upload_file_pyautogui(self, locator: tuple, file: str) -> None:
        """
        使用pyautogui来上传
            缺点：只能选择一个文件，路径中有中文会出问题。
            优点：跨平台。Linux, mac，windows都可以。
            安装：pip install pyautogui -i https://mirrors.aliyun.com/pypi/simple/
        :param locator: 元素（定位方式，定位表达式）
        :param file: 文件绝对路径, 支持传字符串
        """
        logger.info(f"使用pyautogui上传文件 - 定位：{locator} - 文件：{file}")
        # todo 无头模式下会上传文件不成功

        # 定位元素，并点击
        self.click(locator)
        # 系统之间要等待
        self.sleep(3)
        # 上传文件
        pyautogui.write(file)
        self.sleep()
        # 输入回车键, presses表示按的次数，按一次不会生效，有可能是执行太快，建议presses=2
        pyautogui.press("enter", 2)
        self.sleep(3)

    def debug_container(self, locator: tuple):
        """
        调试用，检查元素的属性
        :param locator: 元素（定位方式，定位表达式）
        """
        container = self._wait_for_element(locator, raise_exception=True)

        # 获取容器属性
        properties = {
            'is_displayed': container.is_displayed(),
            'is_enabled': container.is_enabled(),
            'location': container.location,
            'size': container.size,
            'scroll_height': self.execute_js("return arguments[0].scrollHeight", container),
            'client_height': self.execute_js("return arguments[0].clientHeight", container),
            'scroll_top': self.execute_js("return arguments[0].scrollTop", container)
        }

        # 打印属性
        for key, value in properties.items():
            logger.info(f"{key}: {value}")

        # 高亮容器
        self.execute_js("arguments[0].style.border='3px solid red';", container)
        self.sleep(2)

    def wait_for_chart_loading(self, locator: tuple, timeout=10):
        """
        等待图表加载完成（通过类名变化判断）
        :param locator: 元素（定位方式，定位表达式）
        :param timeout: 超时时间
        :return: bool
        """
        try:
            # 等待包含 'el-loading-parent--relative' 的类名消失
            WebDriverWait(self.driver, timeout).until_not(
                lambda _: 'el-loading-parent--relative' in self.get_element_attribute(locator, "class")
            )
            logger.info("图表加载成功")
            return True
        except Exception as e:
            logger.error(f"图表加载超时或失败: {e}")
            return False
