#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : yezhimeng
# @time    : 2024.08.27
# @function: 此文件用于验证模型建模中，统计参数离线计算关于自定义统计参数部分的正确性
# @version : V1

import math
from loguru import logger
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis, zscore


def cus_norargs(data, func):
    """
    自定义统计参数结合
    Abs、Ceil、Cos、Exp、Floor、Frac、Int、Ln、Sin、Round、Sqrt、Tan、Hypot、Max、Min、Power、Sqr（共17个）
    :param data: 源数据，数据类型：列表
    :param func: 函数类型
    """
    func_list = {
        "Abs": "math.fabs", "Ceil": "math.ceil", "Cos": "math.cos", "Exp": "math.exp",
        "Floor": "math.floor", "Frac": "math.modf", "Int": "math.modf", "Ln": "math.log",
        "Sin": "math.sin", "Sqrt": "math.sqrt", "Tan": "math.tan", "Round": "round", "Sqr": ""
    }
    res = []
    if func in func_list.keys():
        if func == "Sqr":
            for num in data:
                res.append(num**2)
        elif func == "Frac":
            for num in data:
                res.append(eval(func_list[func]+"(num)")[0])
        elif func == "Int":
            for num in data:
                res.append(eval(func_list[func]+"(num)")[1])
        else:
            for num in data:
                res.append(eval(func_list[func]+"(num)"))
    elif func == "Power":
        for i in range(len(data[0])):
            res.append(math.pow(data[0][i], data[1][i]))
    elif func == "Hypot":
        for i in range(len(data[0])):
            res.append(math.sqrt(data[0][i]**2+data[1][i]**2))
    elif func == "Max":
        for nums in data:
            res.append(max(nums))
    elif func == "Min":
        for nums in data:
            res.append(min(nums))
    else:
        return "函数不存在，请重新输入"
    return res

def cus_ma(data, window_size):
    """
    计算简单移动平均线——MOVING_AVERAGE
    :param data: 源数据，数据类型：列表
    :param window_size: 移动窗口大小
    """
    series_obj = pd.Series(data)
    moving_average = series_obj.rolling(window=window_size).mean()
    return moving_average.tolist()

def cus_ms(data, window_size, std_type=1):
    """
    计算移动标准差
    :param data: 源数据，数据类型：列表
    :param window_size: 移动窗口大小
    :param std_type: 标准差类型
    :return:
    """
    series_obj = pd.Series(data)
    moving_std = series_obj.rolling(window=window_size).std(ddof=std_type)
    return moving_std.tolist()

def cus_ewma(data, weight):
    """
    计算加权移动平均线——EWMA
    :param data: 源数据，数据类型：列表
    :param weight: 加权值
    """
    series_obj = pd.Series(data)
    ewma = series_obj.ewm(alpha=weight, adjust=False).mean()
    return ewma.tolist()

def cus_cusum(data, avg):
    """
    计算累计和——CUSUM
    :param data: 源数据，数据类型：列表
    :param avg: 目标均值
    """
    series_obj = pd.Series(data)
    susum = series_obj.cumsum()
    res = []
    for i in range(len(susum.values)):
        res.append(susum.values[i] - avg * (i + 1))
    return res

def cus_delta(data, n, functype):
    """
    计算当前值与前N值的差值——Delta
    :param data: 源数据，数据类型：列表
    :param n: 间隔
    :param functype: 间隔方式
    """
    res = []
    if functype == "第":
        for num in data[::-1]:
            res.append(round(num - data[n - 1], 14))
    elif functype == "前第":
        for i in range(len(data)-1, n - 1, -1):
            res.append(round(data[i] - data[i - n], 14))
    else:
        return "functype不正确，请重新输入"
    return res[::-1]

def cus_ratio(data, n, functype):
    """
    计算参数比率——Ratio
    :param data: 源数据，数据类型：列表
    :param n: 间隔
    :param functype: 间隔方式
    """
    res = []
    if functype == "第":
        if data[n - 1] == 0:
            return "第{}个参数作为被除数是0，无法进行计算，直接退出该方法".format(str(n))
        for num in data[::-1]:
            res.append(round(num / data[n - 1], 11))
    elif functype == "前第":
        for i in range(len(data) - 1, n - 1, -1):
            if data[i - n] == 0:
                res.append("null")
                continue
            res.append(round(data[i] / data[i - n], 11))
    else:
        return "functype不正确，请重新输入"
    return res[::-1]

def cus_percentage(data, n, functype):
    """
        计算参数变化百分比——Percentage
        :param data: 源数据，数据类型：列表
        :param n: 间隔
        :param functype: 间隔方式
        """
    res = []
    if functype == "第":
        if data[n - 1] == 0:
            return f"第{n}个参数作为被除数是0，无法进行计算，直接退出该方法"
        for num in data[::-1]:
            res.append(round((num - data[n - 1]) / data[n - 1] * 100, 13))
    elif functype == "前第":
        for i in range(len(data) - 1, n - 1, -1):
            if data[i - n] == 0:
                res.append("null")
                continue
            res.append(round((data[i] - data[i - n]) / data[i - n] * 100, 13))
    else:
        return "functype不正确，请重新输入"
    return res[::-1]

def cus_zscore(data, totalcount, space):
    """
    计算z分数——Z-score
    :param data: 源数据，数据类型：列表
    :param totalcount: 样本总数
    :param space: 样本间隔
    """
    res = []
    reversedata = data[::-1]
    for i in range(len(reversedata) - (totalcount - 1) * space):
        tmp = reversedata[i:i + totalcount * space]
        tmp2 = tmp[::space]
        tmp3 = zscore(tmp2[::-1])
        res.append(tmp3[-1])
    return res[::-1]

def calculate_cpkppk(data, USL, LSL, target) -> dict:
    """
    计算CPK-PPK值
    :param data: 样本数据
    :param USL: 上限值
    :param LSL: 下限值
    :param target: 目标值
    :return: 计算结果字典
    """
    if len(data) < 2:
        logger.error("Warning: 数据点少于 2 个，无法计算 Cpk 和 Ppk")
        return {"average": None, "cpkSigma": None, "ppkSigma": None, "cpk": 0, "ppk": 0, 'ca': None, 'cp': None, 'pp': None}

    df = pd.DataFrame(data, columns=['Measurement'])
    results = {}

    # 计算均值和标准差
    mean = df['Measurement'].mean()
    # 计算 Cpk 标准差 (基于 Range 方法)
    cpk_std_dev = sum(abs(data[i] - data[i + 1]) for i in range(len(data) - 1)) / (len(data) - 1) / 1.128
    if np.isnan(cpk_std_dev) or cpk_std_dev == 0:
        cpk_std_dev = 0.0000001  # 避免除零错误

    # 计算 Ppk 标准差 (基于整体标准差)
    ppk_std_dev = df['Measurement'].std(ddof=1)
    if np.isnan(ppk_std_dev) or ppk_std_dev == 0:
        ppk_std_dev = 0.0000001  # 避免除零错误

    # 计算CPK
    Cpk = min((USL - mean) / (3 * cpk_std_dev), (mean - LSL) / (3 * cpk_std_dev))

    # 计算PPK
    PPK = min((USL - mean) / (3 * ppk_std_dev), (mean - LSL) / (3 * ppk_std_dev))

    # 计算CP
    cp = (USL - LSL) / (6 * cpk_std_dev)

    # 计算PP
    pp = (USL - LSL) / (6 * ppk_std_dev)

    # 计算CA
    if USL - LSL != 0:
        ca = (mean - target) * 2 / (USL - LSL)
        results["ca"] = float(round(ca, 6))

    results["average"] = float(round(mean, 6))
    results["cpkSigma"] = float(round(cpk_std_dev, 6))
    results["ppkSigma"] = float(round(ppk_std_dev, 6))
    results["cpk"] = float(round(Cpk, 6))
    results["ppk"] = float(round(PPK, 6))
    results["cp"] = float(round(cp, 6))
    results["pp"] = float(round(pp, 6))

    return results

def is_normality_fdc(data, alpha=0.05):
    """
    基于偏度和峰度进行正态分布检验
    :param data: 源数据，数据类型：列表
    :param alpha: 显著性水平
    :return: 计算结果字典
    """
    # 计算偏度和峰度
    g1 = skew(data, bias=False)  # 偏度
    g2 = kurtosis(data, fisher=True, bias=False)  # 超额峰度（默认减去3，即与0比较）
    n = len(data)

    # 计算标准正态分布的临界值（Zα/2）
    z_critical = norm.ppf(1 - alpha / 2)  # 双侧检验临界值（如α=0.05时为1.96）

    # 计算Z分数(FDC原型图算法)
    z1 = g1 / np.sqrt(6 / n)
    z2 = (g2 - 3) / np.sqrt(24 / n)

    # 显式的临界值判断逻辑
    skewness_pass = abs(z1) <= z_critical  # 偏度是否在临界范围内
    kurtosis_pass = abs(z2) <= z_critical  # 峰度是否在临界范围内

    # 综合判断结果
    if skewness_pass and kurtosis_pass:
        result = "接受原假设，数据符合正态分布"
    else:
        result = "拒绝原假设，数据不符合正态分布"

    # 返回详细结果（包含临界值和Z分数对比）
    return {
        "检验结果": result,
        "显著性水平α": alpha,
        "标准正态分布临界值(Zα/2)": round(z_critical, 4),
        # 偏度相关
        "偏度系数(g1)": round(g1, 4),
        "偏度Z分数": round(z1, 4),
        "偏度是否通过检验": skewness_pass,
        # 峰度相关
        "峰度系数(g2)": round(g2, 4),
        "峰度Z分数": round(z2, 4),
        "峰度是否通过检验": kurtosis_pass
    }
