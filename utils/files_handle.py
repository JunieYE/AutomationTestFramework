# -*- coding: utf-8 -*-
# @Time    : 2023/3/30 22:34
# @Author  : Flora.Chen
# @File    : files_handle.py
# @Software: PyCharm
# @Desc: 处理文件相关操作
import zipfile
import shutil
import configparser
import yaml
import requests
import random
import os
from loguru import logger
from requests_toolbelt import MultipartEncoder
import pandas as pd
from typing import List, Optional, Any, Dict


def get_files(target: str, start: Optional[str]=None, end: Optional[str]=None) -> List[str]:
    """
    获取目录下所有的文件，以列表的形式返回
    :param target: 目标文件绝对路径
    :param start: 以什么开头，默认为空
    :param end: 以什么结尾，默认为空
    :return: 文件绝对路径列表
    """
    if os.path.isfile(target):
        return []
    files = []
    for dirpath, _, filenames in os.walk(target):
        for filename in filenames:
            file_path = os.path.abspath(os.path.join(dirpath, filename))
            if start and end:
                if filename.startswith(start) and filename.endswith(end):
                    files.append(file_path)
            elif start:
                if filename.startswith(start):
                    files.append(file_path)
            elif end:
                if filename.endswith(end):
                    files.append(file_path)
            else:
                files.append(file_path)
    return files

def get_newest_file(dir_path: str) -> Optional[str]:
    """
    获取目录下最新的文件
    :param dir_path: 目录路径
    :return: 最新文件路径或None
    """
    if os.path.isfile(dir_path):
        return None
    files = [os.path.join(dir_path, f) for f in os.listdir(dir_path) if os.path.isfile(os.path.join(dir_path, f))]
    if not files:
        return None
    newest_file = max(files, key=os.path.getmtime)
    return newest_file

def zip_file(in_path: str, out_path: str) -> None:
    """
    压缩指定文件夹
    :param in_path: 目标文件夹路径
    :param out_path: 压缩文件保存路径+xxxx.zip
    """
    if not os.path.isdir(in_path):
        raise NotADirectoryError(f"目标路径{in_path}不是一个目录，请检查！")
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for path, _, filenames in os.walk(in_path):
            relpath = os.path.relpath(path, in_path)
            for filename in filenames:
                arcname = os.path.join(relpath, filename) if relpath != '.' else filename
                zipf.write(os.path.join(path, filename), arcname)

def delete_dir_file(file_path: str) -> None:
    """
    删除指定目录下的所有文件（不递归删除子目录下文件）
    :param file_path: 目标文件夹路径
    """
    if not os.path.isdir(file_path):
        raise FileNotFoundError("目标目录不存在，不需要删除")
    for item in os.listdir(file_path):
        path = os.path.join(file_path, item)
        if os.path.isfile(path):
            os.remove(path)
        elif os.path.isdir(path):
            os.rmdir(path)

def copy_file(src_file_path: str, dest_dir_path: str) -> str:
    """
    复制一个文件到另一个目录
    :param src_file_path: 源文件路径
    :param dest_dir_path: 目标文件夹路径
    :return: 操作结果提示
    """
    if not os.path.isfile(src_file_path):
        return "源文件路径不存在"
    os.makedirs(dest_dir_path, exist_ok=True)
    try:
        shutil.copy(src_file_path, dest_dir_path)
        return "复制成功"
    except Exception as e:
        return f"复制失败：{e}"

def load_data_from_yaml(file_path: str) -> Any:
    """
    打开yaml文件并获取内容
    :param file_path: 文件路径
    :return: yaml内容
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        return yaml.safe_load(file)

def cope_yaml_data(datas: Dict[str, Any], case_name: str) -> List[Dict[str, Any]]:
    """
    处理case内容
    :param datas: 源数据
    :param case_name: case名称
    :return: 新数据列表
    """
    try:
        modules = datas[case_name]
    except KeyError as e:
        raise ValueError(f"❌ 缺少关键字段: {e}")

    cases = modules.get('cases')
    if cases is None:
        raise ValueError("❌ 'cases' 字段不存在！请检查 YAML 文件格式。")
    if isinstance(cases, dict):
        cases = [cases]
    elif not isinstance(cases, list):
        raise TypeError(f"❌ 'cases' 类型错误，应为列表或字典，实际是 {type(cases).__name__}")

    fields_mapping = {
        'assert公用信息': 'assert_msg',
        '端口公用信息': '端口信息'
    }

    def _merge_fields(case, common_key, target_key):
        common_fields = case.get(common_key)
        target_msgs = case.get(target_key)
        if not isinstance(target_msgs, list):
            raise TypeError(f"❌ '{target_key}' 应该是列表，实际是 {type(target_msgs).__name__}")
        return [{**msg, **common_fields} for msg in target_msgs]

    new_data = []
    for case in cases:
        if not isinstance(case, dict):
            raise TypeError(f"❌ case 内容类型错误，应为字典，实际是 {type(case).__name__}")
        merged_data_map = {target_key: [] for target_key in fields_mapping.values()}
        for common_key, target_key in fields_mapping.items():
            if common_key in case:
                merged_data = _merge_fields(case, common_key, target_key)
                merged_data_map[target_key].extend(merged_data)
                del case[common_key]
        for target_key, merged_data in merged_data_map.items():
            if merged_data:
                case[target_key] = merged_data
        new_data.append(case)
    return new_data

def update_password_in_config(config_path: str, section: str, password_key: str, new_password: str, backup: bool=True) -> bool:
    """
    更新config.ini中的密码配置
    :param config_path: 配置文件路径
    :param section: 配置段名称（如[account]）
    :param password_key: 密码字段名
    :param new_password: 新密码
    :param backup: 是否创建备份，默认True
    :return: 更新是否成功
    """
    try:
        if not os.path.exists(config_path):
            logger.error(f"配置文件不存在: {config_path}")
            return False
        config = configparser.ConfigParser()
        config.read(config_path, "utf-8")
        if not config.has_section(section):
            logger.error(f"配置段不存在: {section}")
            return False
        if backup:
            backup_path = f"{config_path}.bak"
            shutil.copyfile(config_path, backup_path)
            logger.info(f"配置文件备份已创建: {backup_path}")
        config.set(section, password_key, new_password)
        with open(config_path, 'w', encoding='utf-8') as f:
            config.write(f)
        logger.info(f"密码已更新到配置文件: {config_path}")
        return True
    except Exception as e:
        logger.error(f"更新密码失败: {e}")
        return False

def upload_file_multipart(url: str, filepath: str, params: Optional[dict] = None) -> requests.Response:
    """
    上传文件
    :param url: 请求地址
    :param filepath: 文件路径
    :param params: 参数
    :return: requests.Response
    """
    with open(filepath, 'rb') as file:
        data = MultipartEncoder(
            fields={"file": (os.path.basename(filepath), file, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
        )
        file_headers = {"Content-Type": data.content_type}
        response = requests.post(url, params=params, data=data, headers=file_headers)
    return response

class FilesHandle:

    @staticmethod
    def get_secs_message(filepath, val_min=0, val_max=0):
        """
        从文件中提取secs消息内容
        :param filepath: 文件路径
        :param val_min: 最小值
        :param val_max: 最大值
        :return: 消息列表
        """
        with open(filepath, "r") as f:
            msg = f.read()
            for i in range(1, 1 + msg.count("num")):
                msg = msg.replace("num" + str(i), str(random.random() + random.randint(val_min, val_max)))
        return [msg]

    @staticmethod
    def save_datas_to_excel(data: List[dict], filepath: str, sheet_name: str = "Sheet1") -> None:
        """
        保存数据到Excel文件
        :param data: 数据（列表字典）
        :param filepath: 文件路径
        :param sheet_name: 工作表名称
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        df = pd.DataFrame(data)
        with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name=sheet_name)
        logger.info(f"✅ 数据已成功保存到 {filepath}, 工作表：{sheet_name}")
