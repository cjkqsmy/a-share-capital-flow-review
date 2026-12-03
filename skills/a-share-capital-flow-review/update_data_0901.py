#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动更新 2026-09-01 数据到 app_data.json（管线因数据源缺失失败）
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.join(BASE, 'app_data.json')
ad = json.load(open(AD))

DATE = '2026-09-01'
DATE_SHORT = '09/01'

# === 指数数据 ===
# 上证: 3986.30, +0.86%, 成交额约 9520 亿（同花顺数据）
# 深证成指: 14015.00, +0.44%
# 创业板指: 3438.68, +0.42%

# 上证指数
ad['indices']['上证指数']['dates_full'].append(DATE)
ad['indices']['上证指数']['dates'].append(DATE_SHORT)
ad['indices']['上证指数']['close'].append(3986.30)
ad['indices']['上证指数']['pct'].append(0.86)
ad['indices']['上证指数']['amt'].append(9520)

# 深证成指
ad['indices']['深证成指']['dates_full'].append(DATE)
ad['indices']['深证成指']['dates'].append(DATE_SHORT)
ad['indices']['深证成指']['close'].append(14015.00)
ad['indices']['深证成指']['pct'].append(0.44)
ad['indices']['深证成指']['amt'].append(None)

# 创业板指
ad['indices']['创业板指']['dates_full'].append(DATE)
ad['indices']['创业板指']['dates'].append(DATE_SHORT)
ad['indices']['创业板指']['close'].append(3438.68)
ad['indices']['创业板指']['pct'].append(0.42)
ad['indices']['创业板指']['amt'].append(None)

# 科创50（未获取精确数据，标注）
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
# 沪深北三市全天成交 21453 亿元（同花顺数据）
ad['turnover']['dates_full'].append(DATE)
ad['turnover']['dates'].append(DATE_SHORT)
ad['turnover']['total'].append(21453)
ad['turnover_src'] = '同花顺（沪深北三市合计）'

# === 宽度/涨跌停 ===
# 涨停 88 家，跌停 11 家，炸板 30 家，炸板率 25.42%（悟道路数据）
ad['breadth']['dates_full'].append(DATE)
ad['breadth']['dates'].append(DATE_SHORT)
ad['breadth']['up_limit'].append(88)
ad['breadth']['down_limit'].append(11)
ad['breadth']['broken'].append(30)
ad['breadth']['broken_rate'].append(25.42)
ad['breadth']['new_high'].append(None)
ad['breadth']['new_low'].append(None)

# === 两融（T+1，9/1数据待明日更新）===
ad['margin']['dates_full'].append(DATE)
ad['margin']['dates'].append(DATE_SHORT)
ad['margin']['rzye'].append(None)
ad['margin']['rqye'].append(None)

# === 资金流向（公开数据） ===
# 净流入前三：半导体（+70亿）、银行（+55亿）、数字芯片设计（+54亿）
# 净流出：通信线缆、光伏设备、通信设备、房地产、医药
ad['flow']['l1_in'] = [
    {'name': '半导体', 'v': 70.3},
    {'name': '银行', 'v': 55.5},
    {'name': '数字芯片设计', 'v': 54.3},
]
ad['flow']['l1_out'] = [
    {'name': '光伏设备', 'v': -19.6},
    {'name': '房地产', 'v': -18.8},
    {'name': '医药生物', 'v': -15.0},
]
ad['flow']['l2_in'] = []
ad['flow']['l2_out'] = []
ad['flow_src'] = '同花顺资金流向（公开数据，非Wind申万口径）'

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
        {'name': '日经225', 'value': '66311.93', 'change': '-0.14%', 'tone': 'down'},
        {'name': 'KOSPI', 'value': '6820.02', 'change': '+0.46%', 'tone': 'up'},
        {'name': '恒生指数', 'value': '25566.99', 'change': '-0.07%', 'tone': 'down'},
        {'name': '布伦特原油', 'value': '90.49美元/桶', 'change': '+2.71%', 'tone': 'up'},
        {'name': 'COMEX黄金', 'value': '4496.90美元/盎司', 'change': '+0.34%', 'tone': 'up'},
        {'name': '美元指数', 'value': '99.63', 'change': '-0.07%', 'tone': 'down'},
    ]
}

# === 其他元数据 ===
ad['date'] = DATE
ad['generated_at'] = '2026-09-01T16:30:00+08:00'
ad['weekday'] = 2
ad['is_trading_day'] = True
ad['has_review'] = True
ad['has_error'] = True
ad['error_note'] = '管线脚本因服务器缺少Wind/Gildata数据源，在全市场K线宽度重算步骤超时失败。本复盘采用人工补采公开数据，核心数据已交叉核验，部分数据（两融T+1、龙虎榜机构净买入明细、ETF份额变化）待T+1更新或缺失。'

# === 历史新高（未获取） ===
ad['nh_detail'] = {'date': DATE, 'count': None, 'rows': []}

json.dump(ad, open(AD, 'w'), ensure_ascii=False)
print(f'Updated app_data.json for {DATE}')
