#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2025/2/19
# @function: 断言
# @version : V1

class AssertHelper:
    """封装 API 和 UI 的断言逻辑"""

    @staticmethod
    def assert_api_response(response, expected_status, expected_key=None):
        assert response.status_code == expected_status, f"API 状态码错误: {response.status_code}"
        if expected_key:
            assert expected_key in response.json(), f"响应中缺少 {expected_key}"

    @staticmethod
    def assert_json(response, expected_values=None):
        try:
            json_data = response.json()
        except Exception as e:
            raise AssertionError(f"响应解析失败，非有效 JSON 格式！错误信息：{e}\n原始响应内容：{response.text}")

        if not expected_values:
            return  # 没有预期值，则无需校验

        if not isinstance(expected_values, dict):
            raise TypeError(f"expected_values 应该是字典类型，但收到 {type(expected_values)}")

        errors = []
        for key, expected_value in expected_values.items():
            actual_value = json_data.get(key, "__缺失__")  # 避免 KeyError，标记缺失字段
            if actual_value != expected_value:
                errors.append(f"[key='{key}'] 期望: {expected_value} | 实际: {actual_value}")

        assert not errors, f"🚨 JSON 数据对比失败:\n" + "\n".join(errors) + f"\n\n完整响应数据: {json_data}"

    @staticmethod
    def assert_ui_element_text(driver, element_selector, expected_text):
        element = driver.find_element("css selector", element_selector)
        assert element.text == expected_text, f"UI 文本错误: 期望 {expected_text}, 实际 {element.text}"

    def assert_structure(self, expected, actual, path="root", ignore_fields=None, strict=False):
        """
        结构值断言
        :param expected: 预期结果
        :param actual: 实际结果
        :param path: 当前递归路径
        :param ignore_fields: 要忽略对比的路径集合
        :param strict: 是否严格对比（多字段报错），默认宽松（False）
        """
        if ignore_fields is None:
            ignore_fields = set()

        if isinstance(expected, dict):
            assert isinstance(actual, dict), f"{path} 类型不一致: 预期 dict, 实际 {type(actual).__name__}"
            for key in expected:
                current_path = path + f".{key}"
                if current_path in ignore_fields:
                    continue
                assert key in actual, f"{path} 中缺少字段 '{key}'"
                self.assert_structure(expected[key], actual[key], current_path, ignore_fields, strict)
            if strict:
                for key in actual:
                    if key not in expected and path + f".{key}" not in ignore_fields:
                        raise AssertionError(f"{path} 中缺少字段 '{key}'")
        elif isinstance(expected, list):
            assert isinstance(actual, list), f"{path} 类型不一致: 预期 list, 实际 {type(actual).__name__}"
            assert len(expected) == len(
                actual), f"{path} 的列表长度不一致: 预期 {len(expected)}, 实际 {len(actual)}"
            for idx, (exp_item, act_item) in enumerate(zip(expected, actual)):
                self.assert_structure(exp_item, act_item, path + f"[{idx}]", ignore_fields, strict)
        else:
            if path not in ignore_fields:
                assert expected == actual, f"{path} 的值不匹配: 预期 {expected}, 实际 {actual}"
