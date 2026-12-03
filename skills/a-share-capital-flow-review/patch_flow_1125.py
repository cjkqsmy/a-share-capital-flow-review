#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11月25日资金流人工补录：管线东财push2接口在本机被断连(RemoteDisconnected)，
数据经 kimi_fetch 外部抓取东财 push2 行业板块资金流接口交叉核验后人工补录。
口径：东方财富行业板块(申万为主,混含部分东财细分板块)主力净流入 f62，单位亿元，2026-11-25收盘。"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.join(BASE, 'app_data.json')
ad = json.load(open(AD))

l1_in = [
    {'name': '食品饮料', 'v': 6.2},
    {'name': '造纸', 'v': 5.7},
    {'name': '一般零售', 'v': 4.9},
    {'name': '化学制药', 'v': 4.7},
    {'name': '医药生物', 'v': 4.2},
]
l1_out = [
    {'name': '电子', 'v': -209.4},
    {'name': '电力设备', 'v': -49.6},
    {'name': '机械设备', 'v': -42.3},
    {'name': '有色金属', 'v': -29.0},
    {'name': '通信', 'v': -28.8},
]
l2_in = [
    {'name': '白酒Ⅱ', 'v': 6.1},
    {'name': '特种纸', 'v': 5.6},
    {'name': '商贸零售', 'v': 4.7},
    {'name': '百货', 'v': 4.3},
    {'name': '渔业', 'v': 3.7},
]
l2_out = [
    {'name': '半导体', 'v': -126.2},
    {'name': '数字芯片设计', 'v': -63.9},
    {'name': '元件', 'v': -40.3},
    {'name': '印制电路板', 'v': -36.6},
    {'name': '通信设备', 'v': -24.4},
]

ad['flow'] = {'l1_in': l1_in, 'l1_out': l1_out, 'l2_in': l2_in, 'l2_out': l2_out}
ad['flow_src'] = '东方财富push2行业板块资金流（2026-11-25收盘；本机直连接口被断连，经外部抓取交叉核验后人工补录）'
ad['money_flow'] = {
    'date': '2026-11-25（东财行业板块口径，本机直连push2被断连，经外部抓取核验人工补录）',
    'in_top': [{'name': x['name'], 'amt': x['v']} for x in l1_in],
    'out_top': [{'name': x['name'], 'amt': x['v']} for x in l1_out],
}

json.dump(ad, open(AD, 'w'), ensure_ascii=False)
open(os.path.join(BASE, 'app', 'data.js'), 'w').write('window.REVIEW_DATA = ' + json.dumps(ad, ensure_ascii=False) + ';')
print('flow patched:', ad['flow_src'])
