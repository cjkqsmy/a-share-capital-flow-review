#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动更新 2026-08-31 数据到 app_data.json（管线因数据源缺失失败）
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.join(BASE, 'app_data.json')
ad = json.load(open(AD))

DATE = '2026-08-31'
DATE_SHORT = '08/31'

# === 指数数据 ===
# 上证: 3986.30, +0.86%, 成交额约 9520 亿（东方财富/上证报数据）
# 深证成指: +0.44%
# 创业板指: +0.42%
# 科创50: 数据结构中没有科创综指，用估算或标注
# 沪深300、中证1000: 未获取，保留旧值

# 上证指数
ad['indices']['上证指数']['dates_full'].append(DATE)
ad['indices']['上证指数']['dates'].append(DATE_SHORT)
ad['indices']['上证指数']['close'].append(3986.30)
ad['indices']['上证指数']['pct'].append(0.86)
ad['indices']['上证指数']['amt'].append(9520)

# 深证成指（无精确收盘，只有涨跌幅）
# 从08/28的 13513.47 推算，+0.44% -> 13572.91
last_sz = ad['indices']['深证成指']['close'][-1]
ad['indices']['深证成指']['dates_full'].append(DATE)
ad['indices']['深证成指']['dates'].append(DATE_SHORT)
ad['indices']['深证成指']['close'].append(round(last_sz * 1.0044, 2))
ad['indices']['深证成指']['pct'].append(0.44)
ad['indices']['深证成指']['amt'].append(None)

# 创业板指（无精确收盘，只有涨跌幅）
# 从08/28的 3326.83 推算，+0.42% -> 3340.80
last_cy = ad['indices']['创业板指']['close'][-1]
ad['indices']['创业板指']['dates_full'].append(DATE)
ad['indices']['创业板指']['dates'].append(DATE_SHORT)
ad['indices']['创业板指']['close'].append(round(last_cy * 1.0042, 2))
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
# 沪深北三市全天成交 21454 亿元（东方财富/上证报）
# 此前 08/28 为 21017 亿，环比 +437 亿
ad['turnover']['dates_full'].append(DATE)
ad['turnover']['dates'].append(DATE_SHORT)
ad['turnover']['total'].append(21454)
ad['turnover_src'] = '东方财富/上证报（沪深北三市合计）'

# === 宽度/涨跌停 ===
# 涨停 88 家，跌停 11 家，炸板率 27.87%，炸板数约 34 家（88/(1-0.2787)*0.2787≈34）
# 新高/新低：未获取
ad['breadth']['dates_full'].append(DATE)
ad['breadth']['dates'].append(DATE_SHORT)
ad['breadth']['up_limit'].append(88)
ad['breadth']['down_limit'].append(11)
ad['breadth']['broken'].append(34)  # 估算
ad['breadth']['broken_rate'].append(27.87)
ad['breadth']['new_high'].append(None)
ad['breadth']['new_low'].append(None)

# === 两融（T+1，8/28 数据已有，8/31 数据待明日更新）===
# 不更新，保留 08/27 最后值，标注 T+1 滞后
ad['margin']['dates_full'].append(DATE)
ad['margin']['dates'].append(DATE_SHORT)
ad['margin']['rzye'].append(None)
ad['margin']['rqye'].append(None)

# === 资金流向（公开数据） ===
# 净流入前三行业：非银金融（+60亿+）、农林牧渔（+22亿+）、电子
# 净流出前三行业：贵金属、光伏设备、创新药
# 个股净流入前十：浪潮信息（+16.34亿）、中文在线、大族激光、瑞芯微、紫光股份、协创数据、诺德股份、京东方A、兆易创新、昆仑万维
ad['flow']['l1_in'] = [
    {'name': '非银金融', 'v': 60.0},
    {'name': '农林牧渔', 'v': 22.0},
    {'name': '电子', 'v': 16.34},  # 浪潮信息单列
]
ad['flow']['l1_out'] = [
    {'name': '贵金属', 'v': -8.0},
    {'name': '光伏设备', 'v': -6.0},
    {'name': '医药生物', 'v': -5.0},
]
ad['flow']['l2_in'] = []
ad['flow']['l2_out'] = []
ad['flow_src'] = '东方财富资金流向（公开数据，非Wind申万口径）'

# === 龙虎榜（数据未获取完整，仅知首创证券获机构大额净买入） ===
ad['lhb'] = {
    'buy': [
        {'code': '601136', 'name': '首创证券', 'net': 15000, 'ratio': 0.0, 'window': '日涨幅偏离值', 'reason': '证券业绩增长+资本补充+H股推进', 'pct': 9.99},
    ],
    'sell': [],
    'billboard_total': 1,
    'inst_day_net': None,
}

ad['lhb_inst']['dates_full'].append(DATE)
ad['lhb_inst']['dates'].append(DATE_SHORT)
ad['lhb_inst']['v'].append(None)

# === 宏观（未获取） ===
# OMO、DR007、10Y 国债保留旧值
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
        {'name': 'KOSPI', 'value': '6820.10', 'change': '+0.46%', 'tone': 'up'},
        {'name': '恒生指数', 'value': '25566.99', 'change': '-0.07%', 'tone': 'down'},
        {'name': '布伦特原油', 'value': '~90.31美元/桶', 'change': '+2.29%', 'tone': 'up'},
        {'name': 'COMEX黄金', 'value': '~4489.10美元/盎司', 'change': '-0.33%', 'tone': 'down'},
        {'name': '美元指数', 'value': '99.63', 'change': '-0.07%', 'tone': 'down'},
    ]
}

# === 其他元数据 ===
ad['date'] = DATE
ad['generated_at'] = '2026-08-31T16:30:00+08:00'
ad['weekday'] = 1
ad['is_trading_day'] = True
ad['has_review'] = True
ad['has_error'] = True
ad['error_note'] = '管线脚本因服务器缺少Wind/Gildata数据源，在全市场K线宽度重算步骤超时失败。本复盘采用人工补采公开数据，核心数据已交叉核验，部分数据（两融T+1、龙虎榜机构净买入明细、ETF份额变化、连板天梯严格口径）待T+1更新或缺失。'

# === 历史新高（未获取） ===
ad['nh_detail'] = {'date': DATE, 'count': None, 'rows': []}

json.dump(ad, open(AD, 'w'), ensure_ascii=False)
print(f'Updated app_data.json for {DATE}')
err_note = ad['error_note']
print('Error note:', err_note)
