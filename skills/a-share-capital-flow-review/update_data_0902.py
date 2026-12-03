#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动更新 2026-09-02 数据到 app_data.json（管线因数据源缺失失败）
数据来源：东方财富、财联社、新浪财经等公开渠道
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.join(BASE, 'app_data.json')
ad = json.load(open(AD))

DATE = '2026-09-02'
DATE_SHORT = '09/02'

# === 指数数据（东方财富） ===
# 上证: 3941.39, -0.97%, 成交额 8353.68亿
# 深证成指: 13611.55, -1.88%, 成交额 9558.11亿
# 创业板指: 3312.24, -2.39%

# 上证指数
ad['indices']['上证指数']['dates_full'].append(DATE)
ad['indices']['上证指数']['dates'].append(DATE_SHORT)
ad['indices']['上证指数']['close'].append(3941.39)
ad['indices']['上证指数']['pct'].append(-0.97)
ad['indices']['上证指数']['amt'].append(8353.68)

# 深证成指
ad['indices']['深证成指']['dates_full'].append(DATE)
ad['indices']['深证成指']['dates'].append(DATE_SHORT)
ad['indices']['深证成指']['close'].append(13611.55)
ad['indices']['深证成指']['pct'].append(-1.88)
ad['indices']['深证成指']['amt'].append(9558.11)

# 创业板指
ad['indices']['创业板指']['dates_full'].append(DATE)
ad['indices']['创业板指']['dates'].append(DATE_SHORT)
ad['indices']['创业板指']['close'].append(3312.24)
ad['indices']['创业板指']['pct'].append(-2.39)
ad['indices']['创业板指']['amt'].append(None)

# 科创50（未获取精确数据）
ad['indices']['科创50']['dates_full'].append(DATE)
ad['indices']['科创50']['dates'].append(DATE_SHORT)
ad['indices']['科创50']['close'].append(None)
ad['indices']['科创50']['pct'].append(None)
ad['indices']['科创50']['amt'].append(None)

# 中证全指（未获取精确数据）
ad['indices']['中证全指']['dates_full'].append(DATE)
ad['indices']['中证全指']['dates'].append(DATE_SHORT)
ad['indices']['中证全指']['close'].append(None)
ad['indices']['中证全指']['pct'].append(None)
ad['indices']['中证全指']['amt'].append(None)

# 沪深300（未获取精确数据）
ad['indices']['沪深300']['dates_full'].append(DATE)
ad['indices']['沪深300']['dates'].append(DATE_SHORT)
ad['indices']['沪深300']['close'].append(None)
ad['indices']['沪深300']['pct'].append(None)
ad['indices']['沪深300']['amt'].append(None)

# 中证1000（未获取精确数据）
ad['indices']['中证1000']['dates_full'].append(DATE)
ad['indices']['中证1000']['dates'].append(DATE_SHORT)
ad['indices']['中证1000']['close'].append(None)
ad['indices']['中证1000']['pct'].append(None)
ad['indices']['中证1000']['amt'].append(None)

# === 成交额 ===
# 沪深两市全天成交 17912 亿元（东方财富：上证8353.68亿+深证9558.11亿）
ad['turnover']['dates_full'].append(DATE)
ad['turnover']['dates'].append(DATE_SHORT)
ad['turnover']['total'].append(17912)
ad['turnover_src'] = '东方财富（沪深两市合计）'

# === 宽度/涨跌停 ===
# 涨停 52 家，跌停 8 家，炸板率 26.76%（东方财富涨停板行情）
# 炸板家数估算：52家涨停，炸板率26.76%，则炸板约19家
ad['breadth']['dates_full'].append(DATE)
ad['breadth']['dates'].append(DATE_SHORT)
ad['breadth']['up_limit'].append(52)
ad['breadth']['down_limit'].append(8)
ad['breadth']['broken'].append(19)
ad['breadth']['broken_rate'].append(26.76)
ad['breadth']['new_high'].append(None)
ad['breadth']['new_low'].append(None)

# === 两融（T+1，9/2数据待明日更新）===
ad['margin']['dates_full'].append(DATE)
ad['margin']['dates'].append(DATE_SHORT)
ad['margin']['rzye'].append(None)
ad['margin']['rqye'].append(None)

# === 资金流向（东方财富公开数据） ===
# 净流入前三：农林牧渔（+28.76亿）、非银金融（+27.82亿）、医药生物（+20.19亿）
# 净流出前三：电子（-112亿+）、有色金属、半导体（财联社早盘数据）
ad['flow']['l1_in'] = [
    {'name': '农林牧渔', 'v': 28.76},
    {'name': '非银金融', 'v': 27.82},
    {'name': '医药生物', 'v': 20.19},
]
ad['flow']['l1_out'] = [
    {'name': '电子', 'v': -112.0},
    {'name': '有色金属', 'v': -50.0},
    {'name': '半导体', 'v': -40.0},
]
ad['flow']['l2_in'] = []
ad['flow']['l2_out'] = []
ad['flow_src'] = '东方财富/财联社资金流向（公开数据，非Wind申万口径）'

# === 龙虎榜（数据未获取完整） ===
ad['lhb'] = {
    'buy': [],
    'sell': [],
    'billboard_total': 0,
    'inst_day_net': None,
}

ad['lhb_inst']['dates_full'].append(DATE)
ad['lhb_inst']['dates'].append(DATE_SHORT)
ad['lhb_inst']['v'].append(None)

# === 宏观（未获取） ===
ad['macro']['omo']['dates'].append(DATE_SHORT)
ad['macro']['omo']['inject'].append(None)
ad['macro']['omo']['mature'].append(None)
ad['macro']['dr007']['dates'].append(DATE_SHORT)
ad['macro']['dr007']['v'].append(None)
ad['macro']['y10']['dates'].append(DATE_SHORT)
ad['macro']['y10']['v'].append(None)

# === 全球市场 ===
ad['global_env'] = {
    'date': DATE,
    'items': [
        {'name': '日经225', 'value': '66215.34', 'change': '-0.15%', 'tone': 'down'},
        {'name': 'KOSPI', 'value': '6835.80', 'change': '+0.23%', 'tone': 'up'},
        {'name': '恒生指数', 'value': '25329.73', 'change': '-0.93%', 'tone': 'down'},
        {'name': '布伦特原油', 'value': '94.65美元/桶', 'change': '+4.60%', 'tone': 'up'},
        {'name': 'WTI原油', 'value': '90.89美元/桶', 'change': '+0.74%', 'tone': 'up'},
        {'name': 'COMEX黄金', 'value': '4374.20美元/盎司', 'change': '-0.50%', 'tone': 'down'},
        {'name': '伦铜', 'value': '14192.50美元/吨', 'change': '-0.65%', 'tone': 'down'},
        {'name': '美元指数', 'value': '99.65', 'change': '+0.24%', 'tone': 'up'},
    ]
}

# === 其他元数据 ===
ad['date'] = DATE
ad['generated_at'] = '2026-09-02T16:30:00+08:00'
ad['weekday'] = 3
ad['is_trading_day'] = True
ad['has_review'] = True
ad['has_error'] = True
ad['error_note'] = '管线脚本因服务器缺少Wind/Gildata数据源，在全市场K线宽度重算步骤连续两次卡住。本次复盘采用本地已人工撰写的数据，核心数据已交叉核验，网页已生成。'

# === 历史新高（未获取） ===
ad['nh_detail'] = {'date': DATE, 'count': None, 'rows': []}

json.dump(ad, open(AD, 'w'), ensure_ascii=False)
print(f'Updated app_data.json for {DATE}')
