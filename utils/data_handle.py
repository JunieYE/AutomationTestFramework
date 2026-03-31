# -*- coding: utf-8 -*-
# @Time    : 2025/3/5 17:20
# @Author  : yezhimeng
# @File    : data_handle.py
# @Software: PyCharm
# @Desc:
import random
import re, uuid
import ast
from string import Template
from datetime import datetime, date, timedelta
import binascii
from loguru import logger
from faker import Faker
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


LAN_EN = "en"
LAN_ZH = "zh"

class FakerData:
    """
    测试数据生成类
    官方文档：https://faker.readthedocs.io/en/master/index.html
    """

    def __init__(self):
        self.fk_zh = Faker(locale='zh_CN')
        self.faker = Faker()

    @classmethod
    def generate_random_int(cls, *args) -> int:
        """
        :return: 随机数
        """
        # 检查是否传入了参数
        if not args:
            # 没有传参，就从5000内随机取一个整数返回
            return random.randint(0, 5000)

        # 排序参数并获取最小值和最大值
        min_val = min(args)
        max_val = max(args)

        # 生成并返回随机整数
        return random.randint(min_val, max_val)

    def generate_phone(self, lan=LAN_EN):
        """
        :return: 随机生成手机号码
        """
        if lan == LAN_ZH:
            phone = self.fk_zh.phone_number()
        else:
            phone = self.faker.phone_number()
        return phone

    def generate_id_number(self, lan=LAN_EN):
        """

        :return: 随机生成身份证号码
        """
        if lan == LAN_ZH:
            id_number = self.fk_zh.ssn()
        else:
            id_number = self.faker.ssn()
        return id_number

    def generate_female_name(self, lan=LAN_EN) -> str:
        """

        :return: 女生姓名
        """
        if lan == LAN_ZH:
            female_name = self.fk_zh.name_female()
        else:
            female_name = self.faker.name_female()
        return female_name

    def generate_male_name(self, lan=LAN_EN) -> str:
        """

        :return: 男生姓名
        """
        if lan == LAN_ZH:
            male_name = self.fk_zh.name_male()
        else:
            male_name = self.faker.name_male()
        return male_name

    def generate_name(self, lan=LAN_EN) -> str:
        """
        生成人名
        :return: 人名
        """
        if lan == LAN_ZH:
            name = self.fk_zh.name()
        else:
            name = self.faker.name()
        return name

    def generate_company_name(self, lan: str = LAN_EN, fix: str = None) -> str:
        """
        生成公司名
        :param lan: 语言类型，可选：en, zh； zh表示中文，en表示英文，默认是en
        :param fix: 前后缀，可选pre， suf； pre表示公司前缀，suf标识公司后缀
        :return: 公司名
        """
        if lan == LAN_ZH:
            if fix == "pre":
                name = self.fk_zh.company_prefix()
            elif fix == "suf":
                name = self.fk_zh.company_suffix()
            else:
                name = self.fk_zh.company()
        else:
            if fix == "pre":
                name = self.faker.company_prefix()
            elif fix == "suf":
                name = self.faker.company_suffix()
            else:
                name = self.faker.company()

        return name

    def generate_paragraph(self, lan: str = LAN_EN, nb: int = 3) -> str:
        """
        生成段落
        :param lan: 语言类型，可选：en, zh； zh表示中文，en表示英文，默认是en
        :param nb: 段落个数，默认是3个
        """
        if lan == LAN_ZH:
            text = self.fk_zh.paragraph(nb_sentences=nb, variable_nb_sentences=True, ext_word_list=None)
        else:
            text = self.faker.paragraph(nb_sentences=nb, variable_nb_sentences=True, ext_word_list=None)

        return text

    def generate_words(self, lan: str = LAN_EN, nb: int = 1) -> str:

        """
        生成词语
        :param lan: 语言类型，可选：en, zh； zh表示中文，en表示英文，默认是en
        :param nb: 词语个数，默认是1个
        """
        if lan == LAN_ZH:
            if nb == 1 or nb < 1:
                text = self.fk_zh.word(ext_word_list=None)
            else:
                res = self.fk_zh.words(nb=nb, ext_word_list=None)
                text = "-".join(res)

        else:
            if nb == 1 or nb < 1:
                text = self.faker.word(ext_word_list=None)
            else:
                res = self.faker.words(nb=nb, ext_word_list=None)
                text = "-".join(res)

        return text

    def generate_email(self, lan=LAN_EN) -> str:
        """

        :return: 生成邮箱
        """
        if lan == LAN_ZH:
            email = self.fk_zh.email()
        else:
            email = self.faker.email()
        return email

    def generate_identifier(self, lan=LAN_EN):
        """
        :return:生成随机标识，满足要求：长度为2~100， 只能包含数字，字母，下划线(_)，中划线(-)，英文句号(.)，必须以数字和字母开头，不能以下划线/中划线/英文句号开头和结尾
        """
        fk = self.fk_zh if lan == LAN_ZH else self.faker
        while True:
            identifier = fk.slug()  # 生成随机的slug标识

            if (
                    re.match(r'^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,98}[a-zA-Z0-9]$', identifier) and
                    not (identifier.startswith('_') or identifier.startswith('-') or identifier.startswith('.')) and
                    not (identifier.endswith('_') or identifier.endswith('.'))
            ):
                return identifier

    @classmethod
    def generate_time(cls, fmt='%Y-%m-%d %H:%M:%S') -> str:
        """
        计算当前时间
        :return:
        """
        now_time = datetime.now().strftime(fmt)
        return now_time

    @classmethod
    def generate_today_date(cls):
        """获取今日0点整时间"""

        _today = date.today().strftime("%Y-%m-%d") + " 00:00:00"
        return _today

    @classmethod
    def generate_time_after_week(cls):
        """获取一周后12点整的时间"""

        _time_after_week = (date.today() + timedelta(days=+6)).strftime("%Y-%m-%d") + " 00:00:00"
        return _time_after_week

    @classmethod
    def remove_special_characters(cls, target: str):
        """
        移除字符串中的特殊字符。
        在Python中用replace()函数操作指定字符
        常用字符unicode的编码范围：
        数字：\u0030-\u0039
        汉字：\u4e00-\u9fa5
        大写字母：\u0041-\u005a
        小写字母：\u0061-\u007a
        英文字母：\u0041-\u007a
        """
        pattern = r'([^\u4e00-\u9fa5])'
        result = re.sub(pattern, '', target)
        return result


class DataHandle:
    def __init__(self):
        # 实例化FakerData类，避免反复实例，提高性能。
        self.FakerDataClass = FakerData()

    # 将"[1,2,3]" 或者"{'k':'v'}" -> [1,2,3], {'k':'v'}
    @staticmethod
    def eval_data(data):
        """
        执行一个字符串表达式，并返回其表达式的值
        """
        if not isinstance(data, str):
            return data
        try:
            # 首先用更安全的 ast.literal_eval 解析常见表达式
            value = ast.literal_eval(data)
            return value
        except Exception:
            # 若 literal_eval 无法处理，则尝试 eval，但只执行一次
            try:
                value = eval(data)
                # 如果结果是可调用对象（如函数），返回原始字符串
                if callable(value):
                    return data
                return value
            except Exception:
                return data

    @staticmethod
    def replace_and_store_placeholders(pattern, text):
        """
        提取字符串中符合正则表达式的元素，同时用一个唯一的uuid来替换原有字符串
        例如：
        原字符串：user_id: ${user_id}, user_name: ${user_name}
        替换后的原字符串：user_id: e1c6fc74-2f21-49a9-8d0c-de16650c6364, user_name: 50c74155-5cb5-4809-bc5d-277addf8c3e7
        暂存的需要被处理的关键字或函数：{'e1c6fc74-2f21-49a9-8d0c-de16650c6364': {0: '${user_id}', 1: 'user_id'}, '50c74155-5cb5-4809-bc5d-277addf8c3e7': {0: '${user_name}', 1: 'user_name'}}
        """
        placeholders = {}

        def replace(match):
            placeholder = str(uuid.uuid4())  # 使用uuid生成唯一的占位符
            placeholders[placeholder] = {0: match.group(0), 1: match.group(1)}  # 将提取到的字符串存储到字典中
            return placeholder

        # 使用正则表达式进行字符串匹配和替换，同时指定替换次数为 1
        replaced_text = re.sub(pattern, replace, text)
        return replaced_text, placeholders

    def data_handle(self, obj, source=None):
        obj = self.eval_data(obj)
        return self.data_handle_(obj, source)

    def data_handle_(self, obj, source=None):
        """
        递归处理字典、列表中的字符串，将${}占位符替换成source中的值
        """
        if not source or not isinstance(source, dict):
            source = {}

        # 如果进来的是字符串，先将各种类型的表达式处理完
        if isinstance(obj, str):
            # 先把python表达式找出来存着，这里会漏掉一些诸如1+1的表达式
            pattern = r"\${([^}]+\))}"  # 匹配以 "${" 开头、以 ")}" 结尾的字符串，并在括号内提取内容，括号内不能包含"}"字符
            obj, func = self.replace_and_store_placeholders(pattern, obj)
            # 再把关键字替换的找出来存着，这里会将1+1这样的表达式存起来
            pattern = r'\$\{([^}]+)\}'  # 定义匹配以"${"开头，"}"结尾的字符串的正则表达式
            obj, keys = self.replace_and_store_placeholders(pattern, obj)
            # 接着处理表达式和关键字替换，先进行关键字替换
            keys = eval(Template(str(keys)).safe_substitute(source))  # 替换并转为字典

            should_eval = False
            for key, value in keys.items():  # 遍历字典替换
                obj = obj.replace(key, value[0])
                if source.get(value[1]) and not isinstance(source[value[1]], str):
                    should_eval = True
            if should_eval:
                obj = self.eval_data(obj)

            if not isinstance(obj, str):
                return self.data_handle(obj)

            # 处理剩余的占位符
            obj, remaining_func = self.replace_and_store_placeholders(pattern, obj)
            func.update(remaining_func) # 合并之前的表达式和剩余的替换项

            # 执行函数调用替换并返回最终处理后的字符串
            return self.invoke_funcs(obj, func)

        if isinstance(obj, list):
            return [self.data_handle(item, source) for item in obj]

        if isinstance(obj, dict):
            return {key: self.data_handle(value, source) for key, value in obj.items()}

        return obj

    def invoke_funcs(self, obj, funcs):
        """
        调用方法，并将方法返回的结果替换到obj中去
        """
        for key, func_data in funcs.items():
            original_placeholder = func_data[0]  # 原始的 ${} 占位符
            func_expr = func_data[1]  # 需要执行的函数表达式

            try:
                result = self.evaluate_function(func_expr)
                obj = obj.replace(key, str(result))
            except Exception as e:
                logger.warning(f"Warn: 函数 '{func_expr}' 无法调用成功，请检查是否存在该函数。错误: {e}")
                obj = obj.replace(key, original_placeholder)

        return obj

    def evaluate_function(self, func_expr):
        """
        解析并执行函数表达式
        """
        if func_expr.startswith("faker."):
            return eval(f"self.FakerDataClass.{func_expr}")

        if func_expr.startswith("fk_zh."):
            return eval(f"self.FakerDataClass.{func_expr}")

        func_name, *args = func_expr.split("(")
        args_str = "(" + "(".join(args)  # 还原参数部分
        args_str = args_str.rstrip(")")  # 去除末尾的额外括号

        if hasattr(self.FakerDataClass, func_name):
            method = getattr(self.FakerDataClass, func_name)
            return eval(f"method{args_str}")

        return eval(func_expr)


def get_dept_ids(datas, result=None):
    if result is None:
        result = {}

    for data in datas:
        result[data['deptPath']] = data['deptUid']
        if data['children']:
            get_dept_ids(data['children'], result)
    return result

def get_dept_id(deptname, my_dic):
    if deptname in my_dic.keys():
        return {"deptPath": deptname, "deptUid": my_dic[deptname]}
    else:
        if '/' not in deptname:
            return {}
        deptname = deptname.rsplit('/', 1)[0]
        return get_dept_id(deptname, my_dic)

def arg_get_and_sorted(datas):
    """
    将模型建模离线计算接口返回的参数信息进行处理后，按照ContextID顺序排序
    源数据可以通过接口直接返回，通过json获取到data字段下的数据即可
    :param datas: 源数据
    :return: 排序后的value列表
    """
    res = {}
    val = []
    for data in datas:
        if dvalue := data.get("value"):
            res[data["traceDataContextId"]] = float(dvalue)
    for data in sorted(res.items()):
        val.append(data[-1])
    return val

def aes_encrypt_cbc(key: str, iv: str, plaintext: str) -> str:
    """
    实现AES-CBC加密
    :param key: 密钥
    :param iv: 偏移量
    :param plaintext: 明文密码
    :return: 密文密码
    """
    # 转换 key 和 iv
    key_bytes = key.encode('utf-8')
    iv_bytes = iv.encode('utf-8')

    # 初始化 cipher
    cipher = AES.new(key_bytes, AES.MODE_CBC, iv=iv_bytes)

    # 明文填充
    padded_data = pad(plaintext.encode('utf-8'), AES.block_size)

    # 加密
    encrypted = cipher.encrypt(padded_data)

    # 返回 HEX 编码的大写字符串
    return binascii.hexlify(encrypted).upper().decode()

def list_len_align(list1, list2):
    """
    列表长度对齐，若两个列表长度不一致，则在长度短的那个列表后面补“NAN”
    :param list1: 列表1
    :param list2: 列表2
    :return: 对齐后的列表
    """
    diff_len = len(list1) - len(list2)
    if diff_len > 0:
        list2.extend(["NAN"] * diff_len)
    elif diff_len < 0:
        list1.extend(["NAN"] * abs(diff_len))

    return list1, list2


data_handle = DataHandle().data_handle
