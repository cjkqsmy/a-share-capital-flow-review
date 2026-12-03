#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文案写入模板（第三步：管线绝不覆盖 text/ladder/outlook，每天人工判断后运行本脚本）
用法：复制本文件，把 <<...>> 占位替换为当日判断，然后 python3 write_copy.py
结构与字段说明见 操作手册.md「数据结构 schema」一节。
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.join(BASE, 'app_data.json')
ad = json.load(open(AD))
DATE = '<<YYYY-MM-DD>>'

ad['text'] = {
 'title': '<<X月X日A股资金面复盘：一句话点题（量能+主线+情绪）>>',
 'hero_sub': '<<指数涨跌｜成交额与环比｜涨停/连板/晋级率｜龙虎榜机构净买入>>',
 'conclusion': '<<核心结论：<b>4-8字定性</b>。三段式：①指数与量能事实 ②资金主线与结构（谁是流入主力、谁在退潮）③隐忧或验证点（两融/机构/ETF/宏观的异常信号）>>',
 'strip': [  # 固定8个chip，tone: up/down/flat
  {'label': '上证指数', 'value': '<<收盘>>', 'sub': '<<涨跌幅+短语>>', 'tone': 'up'},
  {'label': '两市成交', 'value': '<<X亿>>', 'sub': '<<环比±X亿 放量/缩量>>', 'tone': 'flat'},
  {'label': '涨停/跌停', 'value': '<<X / X>>', 'sub': '<<环比变化>>', 'tone': 'up'},
  {'label': '炸板率', 'value': '<<X%>>', 'sub': '<<环比/封板率>>', 'tone': 'flat'},
  {'label': '连板晋级率', 'value': '<<X%>>', 'sub': '<<N/M（财联社）>>', 'tone': 'flat'},
  {'label': '最高板', 'value': '<<X连板>>', 'sub': '<<个股名>>', 'tone': 'flat'},
  {'label': '两融余额', 'value': '<<X亿>>', 'sub': '<<环比±X亿 连增/终结>>', 'tone': 'up'},
  {'label': '机构净买入', 'value': '<<±X亿>>', 'sub': '<<转正/转负/延续>>', 'tone': 'flat'},
 ],
 'ladder_title': '<<连板天梯（X月X日，严格连板N只，最高X板）>>',
 'notes': {
  's1': '<<①总量与量能导读：指数表现+成交额环比+量能定性（放量/缩量/量价配合）>>',
  's2': '<<②宽度与情绪导读：涨跌停/炸板率/晋级率变化+高位股反馈（断板/天地板/反包案例）+历史新高个股行业分布（引用nh_detail数据）>>',
  's3': '<<③两融导读：最新余额(T+1日期)+环比+连增/连减天数+杠杆与指数是否背离+下一验证点>>',
  's4': '<<④资金流导读：一级/二级流入流出前二名+资金主攻方向叙事+板块内个股印证（谁涨停）>>',
  's5': '<<⑤龙虎榜导读：上榜总数+机构当日净买入合计及环比+买入榜前2（金额/占比/当日涨跌幅/为何上榜）+卖出榜前2（涨停日派发或跌停承接）>>',
  's6': '<<⑥ETF导读：五只成交合计环比+份额变化方向(T+1)+与两融/指数的对照结构>>',
  's7': '<<⑦宏观导读：OMO投放/到期/净投放+DR007与10Y最新值与变动+流动性定性>>',
  's8': '<<⑧展望回顾+预告：上一期6条信号逐条验证（✓/✗与命中率）+次日关注信号清单>>',
 },
 'foot': '数据来源：Wind（指数/成交/两融/申万资金流/ETF/申万行业）、东方财富数据中心（龙虎榜机构席位）、Gildata（DR007/10Y国债/OMO）、同花顺与新浪财经（K线/涨停池交叉验证）、财联社（连板口径与晋级率）。历史新高口径：收盘价创前复权约7年窗口（last1800）新高，剔除ST/退市股；上市不足窗口期即为上市以来新高。连板天梯为严格连板口径（连续涨停），经K线逐只核验。本页仅供参考，不构成投资建议。',
}

ad['ladder'] = {
 'date': DATE,
 'max_lianban': 0,  # <<最高板数>>
 'source': '<<财联社连板股分析（晋级率X%）＋K线严格核验（严格连板N只；与财联社口径关系说明）>>',
 'ladder': [
  {'lbc': 0, 'name': '<<个股>>', 'theme': '<<题材（从财联社/网易金股通/同花顺复盘文章取）>>'},
 ],
}

ad['outlook'] = {
 'date': DATE,
 'next_trade_date': '<<下一交易日 YYYY-MM-DD>>',
 'signals': [  # 固定6条：建议维度=情绪/主线/量能/杠杆/机构/流动性(或指数/事件)
  {'tag': '情绪', 'title': '<<一句话问题式标题>>',
   'watch': '<<观察：次日盯什么（具体个股/阈值/事件）>>',
   'scenarios': [
    {'prob': 40, 'label': '<<情景A>>', 'desc': '<<触发条件与后果>>', 'tone': 'up'},
    {'prob': 35, 'label': '<<情景B>>', 'desc': '<<>>', 'tone': 'flat'},
    {'prob': 25, 'label': '<<情景C>>', 'desc': '<<>>', 'tone': 'down'}]},  # 概率合计必须=100
 ],
}

json.dump(ad, open(AD, 'w'), ensure_ascii=False)
open(os.path.join(BASE, 'app', 'data.js'), 'w').write('window.REVIEW_DATA = ' + json.dumps(ad, ensure_ascii=False) + ';')
print('written. ladder =', len(ad['ladder']['ladder']), '| outlook signals =', len(ad['outlook']['signals']))
