#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动更新 2026-10-19 数据到 app_data.json（管线在全市场K线宽度重算步骤被系统终止，同8月24日故障）
数据来源：新浪财经行情中心、东方财富收评、新华财经、财闻网（日韩股市）、TradingKey（布伦特原油）、lianban.net涨停统计
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.join(BASE, 'app_data.json')
ad = json.load(open(AD))

DATE = '2026-10-19'
DATE_SHORT = '10/19'

def app_idx(name, close, pct, amt=None):
    idx = ad['indices'][name]
    idx['dates_full'].append(DATE)
    idx['dates'].append(DATE_SHORT)
    idx['close'].append(close)
    idx['pct'].append(pct)
    idx['amt'].append(amt)

# === 指数（新华财经/东方财富收评，交易所口径）===
app_idx('上证指数', 3730.92, 0.39)
app_idx('深证成指', 11817.42, 0.13)
app_idx('创业板指', 2746.29, -0.94)
app_idx('科创50', 1329.19, -2.17)
app_idx('沪深300', None, None)
app_idx('中证1000', None, None)
app_idx('中证全指', None, None)

# === 成交额（新浪：1.45万亿，较昨日-1202.66亿 -7.66% → 14488亿）===
ad['turnover']['dates_full'].append(DATE)
ad['turnover']['dates'].append(DATE_SHORT)
ad['turnover']['total'].append(14488)
ad['turnover_src'] = '新浪财经（沪深北三市合计）'

# === 宽度/涨跌停 ===
# lianban.net 截至15:51：涨停46家、连板11家、最高3板、炸板21家 → 炸板率 21/(46+21)=31.3%
# 新浪行情中心：涨跌停家数 49:25（含ST全口径）
ad['breadth']['dates_full'].append(DATE)
ad['breadth']['dates'].append(DATE_SHORT)
ad['breadth']['up_limit'].append(46)
ad['breadth']['down_limit'].append(25)
ad['breadth']['up_limit_all'].append(49)
ad['breadth']['down_limit_all'].append(25)
ad['breadth']['broken'].append(21)
ad['breadth']['broken_rate'].append(31.3)
ad['breadth']['new_high'].append(None)   # 今日未获取
ad['breadth']['new_low'].append(None)    # 今日未获取

# === 两融：10-16全市场合计未完整披露（仅沪市12582亿），冻结在10-15（24742亿），T+1待补 ===
# 不在 margin 序列追加

# === 主力资金流：无申万行业明细，冻结旧值；全市场主力净流入-85.17亿（新浪）写入文案 ===

# === 龙虎榜：今日席位数据交易所未发布，留空待T+1 ===
ad['lhb'] = {'buy': [], 'sell': [], 'billboard_total': 0, 'inst_day_net': 0.0}

# === 全球市场（财闻网 10-19 收盘 / TradingKey / 上周五贵金属）===
ad['global'] = {
    'nikkei': {'close': 64916.70, 'change_pct': -0.62},
    'kospi': {'close': 5811.43, 'change_pct': 2.5},
    'hsi': {'close': None, 'change_pct': None},
    'gold': {'close': 4165.40, 'change_pct': -0.13},   # 10-16 现货收盘
    'wti': {'close': 101.40, 'change_pct': 3.51},      # 10-16 收盘
    'brent': {'close': 105.51, 'change_pct': -2.08},   # 10-19 亚市盘中
    'copper': {'close': None, 'change_pct': None},
    'dxy': {'close': 101.84, 'change_pct': -0.21},     # 10-16 收盘
}

# === 涨停池汇总 ===
ad['zt_pool'] = {
    'zt_count': 46,
    'zt_count_source': 'lianban.net 严格口径（截至15:51，未定版）；新浪行情中心全口径涨跌停 49:25；双口径披露',
    'dt_count': 25,
    'lianban_count': 11,
    'lianban_max': 3,
    'lianban_source': '新闻交叉验证：3板 吉大正元/东方嘉盛；2板 东安动力/长春一东/万丰奥威/保隆科技 等，完整名单待T+1核验',
}

ad['index'] = {'sh_close': 3730.92, 'sh_change_pct': 0.39, 'sz_close': 11817.42, 'sz_change_pct': 0.13, 'cy_close': 2746.29, 'cy_change_pct': -0.94}
ad['volume'] = {'total_turnover': 14488, 'total_turnover_prev': 15554, 'turnover_change': -1066, 'up_count': 2302, 'down_count': 3161}
ad['date'] = DATE
ad['generated_at'] = '2026-10-19 16:55 (手动更新，管线故障降级)'

json.dump(ad, open(AD, 'w'), ensure_ascii=False)
print('data updated for', DATE)
