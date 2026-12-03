#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动更新 2026-10-20 数据到 app_data.json（管线在①指数/成交步骤崩溃，同8月24日/10月19日故障：无Wind/Gildata，腾讯快照兜底失败）
数据来源：东方财富收评、财联社涨停分析(收盘定版)、同花顺复盘、科创板收评、21财经、国际金融要情、lianban.net涨停统计
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.join(BASE, 'app_data.json')
ad = json.load(open(AD))

DATE = '2026-10-20'
DATE_SHORT = '10/20'

def app_idx(name, close, pct, amt=None):
    idx = ad['indices'][name]
    idx['dates_full'].append(DATE)
    idx['dates'].append(DATE_SHORT)
    idx['close'].append(close)
    idx['pct'].append(pct)
    idx['amt'].append(amt)

# === 指数（东方财富收评15:04/科创板收评15:05，交易所口径）===
app_idx('上证指数', 3735.37, 0.12)
app_idx('深证成指', 11801.29, -0.14)
app_idx('创业板指', 2739.20, -0.26)
app_idx('科创50', 1342.42, 1.00)
app_idx('沪深300', None, None)
app_idx('中证1000', None, None)
app_idx('中证全指', None, None)

# === 成交额（东财：沪深两市14561.12亿，较昨日放量约186亿；10-19为新浪三市合计14488亿，口径差异披露）===
ad['turnover']['dates_full'].append(DATE)
ad['turnover']['dates'].append(DATE_SHORT)
ad['turnover']['total'].append(14561)
ad['turnover_src'] = '东方财富（沪深两市口径14561.12亿，较昨日+186亿；昨值14488亿为新浪沪深北三市合计，口径有差异已披露）'

# === 宽度/涨跌停 ===
# 财联社收盘定版：54股涨停、14只连板、29股炸板、封板率65%（不含ST/退市）
# lianban.net 截至15:59同步验证：涨停54、连板14、最高4板、炸板29 → 炸板率 29/(54+29)=34.9%
# lianban：跌停 25家→1家（严格口径）；全市场涨跌 3778:1668（东财收评）
ad['breadth']['dates_full'].append(DATE)
ad['breadth']['dates'].append(DATE_SHORT)
ad['breadth']['up_limit'].append(54)
ad['breadth']['down_limit'].append(1)
ad['breadth']['up_limit_all'].append(None)   # 全口径涨停家数未获取
ad['breadth']['down_limit_all'].append(None) # 全口径跌停家数未获取
ad['breadth']['broken'].append(29)
ad['breadth']['broken_rate'].append(34.9)
ad['breadth']['new_high'].append(None)
ad['breadth']['new_low'].append(None)

# === 两融：T+1冻结，不追加 ===

# === 主力资金流：无申万行业明细，冻结旧值 ===

# === 龙虎榜：今日席位数据交易所尚未发布（约17:30后），留空待T+1 ===
ad['lhb'] = {'buy': [], 'sell': [], 'billboard_total': 0, 'inst_day_net': 0.0}

# === 全球市场（国际金融要情/财经快讯/同花顺 10-20）===
ad['global'] = {
    'nikkei': {'close': 64075.42, 'change_pct': -1.30},
    'kospi': {'close': 5553.08, 'change_pct': -3.73},   # 逾六个月新低
    'hsi': {'close': 23944.41, 'change_pct': -1.00},
    'gold': {'close': None, 'change_pct': None},        # 10-20收盘未获取（10-19现货4140.78美元/盎司）
    'wti': {'close': None, 'change_pct': None},         # 10-20美盘未收盘（14:29报道盘中约98美元/桶，一度冲103）
    'brent': {'close': 109.55, 'change_pct': -0.28},    # 10-20报道最新结算价
    'copper': {'close': None, 'change_pct': None},      # 10-19伦铜14372.50美元/吨 +0.09%
    'dxy': {'close': 101.77, 'change_pct': -0.20},
}

# === 涨停池汇总 ===
ad['zt_pool'] = {
    'zt_count': 54,
    'zt_count_source': '财联社收盘定版（54股涨停、29股炸板、封板率65%，不含ST/退市）；lianban.net截至15:59同步验证：涨停54、连板14、最高4板、炸板29，双源一致',
    'dt_count': 1,
    'lianban_count': 14,
    'lianban_max': 4,
    'lianban_source': '财联社：吉大正元4连板（低空经济+数据安全，一字晋级）；九阳股份12天7板（机器人概念）；百洋股份8天6板（鱼粉）；连板晋级率不足三成（昨11只连板）；午后炸板股多为早盘冲板的老题材高位股',
}

ad['index'] = {'sh_close': 3735.37, 'sh_change_pct': 0.12, 'sz_close': 11801.29, 'sz_change_pct': -0.14, 'cy_close': 2739.20, 'cy_change_pct': -0.26}
ad['volume'] = {'total_turnover': 14561, 'total_turnover_prev': None, 'turnover_change': 186, 'up_count': 3778, 'down_count': 1668}
ad['date'] = DATE
ad['generated_at'] = '2026-10-20 16:45 (手动更新，管线故障降级)'

json.dump(ad, open(AD, 'w'), ensure_ascii=False)
print('data updated for', DATE)
