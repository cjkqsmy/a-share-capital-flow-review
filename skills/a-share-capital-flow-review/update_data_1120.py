#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动更新 2026-11-20 数据到 app_data.json
管线在②全市场K线宽度重算卡死后被SIGTERM（同8月24日/10月19-20日故障：无Wind/Gildata）。
本脚本数据源：腾讯行情快照（指数，人工直连接口）、财联社涨停分析收盘定版、同花顺涨停池两日交集（连板严格核验）、
东方财富push2行业资金流接口、新华财经/财新收评、央广财经早报（隔夜外盘22:30快照）。
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.join(BASE, 'app_data.json')
ad = json.load(open(AD))

DATE = '2026-11-20'
DATE_SHORT = '11/20'

def app_idx(name, close, pct, amt=None):
    idx = ad['indices'][name]
    idx['dates_full'].append(DATE)
    idx['dates'].append(DATE_SHORT)
    idx['close'].append(close)
    idx['pct'].append(pct)
    idx['amt'].append(amt)

# === 指数（腾讯快照15:00后，与东财/财新/财联社收评口径交叉一致；沪指跌幅-1.23%为精确计算，新华财经报道-1.22%为四舍五入）===
app_idx('上证指数', 3533.79, -1.23)   # 昨收3577.62 最低3500.83
app_idx('深证成指', 10256.39, -3.09)
app_idx('创业板指', 2212.13, -3.54)
app_idx('科创50', 1231.09, -3.12)
app_idx('沪深300', 3954.57, -0.76)   # 盘中翻红，权重护盘
app_idx('中证1000', 5648.63, -4.89)
app_idx('中证全指', None, None)       # 未获取

# === 成交额：沪市7025.74亿+深市7196.27亿=14222亿（腾讯快照），较昨日13051亿放量1171亿；新华财经报道"1.43万亿"为四舍五入口径 ===
ad['turnover']['dates_full'].append(DATE)
ad['turnover']['dates'].append(DATE_SHORT)
ad['turnover']['total'].append(14222)
ad['turnover_src'] = '腾讯快照（沪深两市：沪市7025.74亿+深市7196.27亿=14222亿，较昨日13051亿放量约1171亿；新华财经报道口径1.43万亿系四舍五入）'

# === 宽度/涨跌停 ===
# 财联社收盘定版：28股涨停、连板股3只、7股封板未遂、封板率80%（不含ST/退市）
# 东财涨停池15:34：涨跌停对比28:58、炸板10只、炸板率26.32%（池子口径差异已披露）
# 同花顺涨停池两日交集：连板3只=真视通/盛剑科技/中京电子，与财联社一致
# 新华财经收盘：全市成交额1.43万亿、超5200只个股下跌；财新：盘中最多超5400只飘绿
ad['breadth']['dates_full'].append(DATE)
ad['breadth']['dates'].append(DATE_SHORT)
ad['breadth']['up_limit'].append(28)
ad['breadth']['down_limit'].append(58)
ad['breadth']['up_limit_all'].append(None)
ad['breadth']['down_limit_all'].append(None)
ad['breadth']['broken'].append(7)          # 财联社口径封板未遂7只 → 炸板率20%
ad['breadth']['broken_rate'].append(20.0)  # 7/(28+7)；东财口径炸板率26.32%(10/38)双披露
ad['breadth']['new_high'].append(4)        # 四大行创历史新高（财新）
ad['breadth']['new_low'].append(None)

# === 两融：T+1冻结，不追加 ===

# === 主力资金流（东方财富push2行业板块资金流接口，人工补录；申万一级仅3行业净流入）===
ad['flow'] = {
 'l1_in': [{'name': '农林牧渔', 'v': 2.3}, {'name': '美容护理', 'v': 1.5}, {'name': '石油石化', 'v': 0.3}],
 'l1_out': [{'name': '电子', 'v': -130.3}, {'name': '电力设备', 'v': -45.5}, {'name': '医药生物', 'v': -42.5}, {'name': '计算机', 'v': -39.8}, {'name': '机械设备', 'v': -31.4}],
 'l2_in': [{'name': '印制电路板', 'v': 20.4}, {'name': '元件', 'v': 18.7}, {'name': '制冷空调设备', 'v': 7.1}, {'name': '其他数字媒体', 'v': 5.1}, {'name': '其他农产品加工', 'v': 5.0}],
 'l2_out': [{'name': '半导体', 'v': -109.5}, {'name': '数字芯片设计', 'v': -63.2}, {'name': '通信设备', 'v': -28.6}, {'name': '集成电路封测', 'v': -22.9}, {'name': '计算机设备', 'v': -21.2}],
}
ad['flow_src'] = '东方财富push2行业板块资金流接口（2026-11-20收盘，人工补录；申万一级仅农林牧渔/美容护理/石油石化3行业净流入）'

ad['money_flow'] = {
 'date': '2026-11-20（东财行业板块口径，人工补录自push2接口）',
 'in_top': [{'name': '农林牧渔', 'amt': 2.3}, {'name': '美容护理', 'amt': 1.5}, {'name': '石油石化', 'amt': 0.3}],
 'out_top': [{'name': '电子', 'amt': -130.3}, {'name': '电力设备', 'amt': -45.5}, {'name': '医药生物', 'amt': -42.5}, {'name': '计算机', 'amt': -39.8}, {'name': '机械设备', 'amt': -31.4}],
 'stock_in': [], 'stock_out': [],
}

# === 龙虎榜：今日席位数据交易所尚未发布（约17:30后），留空待T+1 ===
ad['lhb'] = {'buy': [], 'sell': [], 'billboard_total': 0, 'inst_day_net': 0.0}
# lhb_inst 时间序列追加 null（未发布）
ad['lhb_inst']['dates_full'].append(DATE)
ad['lhb_inst']['dates'].append(DATE_SHORT)
ad['lhb_inst']['v'].append(None)

# === 历史新高：仅防御品种（财新11-20：四大行股价创新高）===
ad['nh_detail'] = {'date': DATE, 'count': 4, 'rows': [
 {'code': '601398', 'name': '工商银行', 'ind2': '银行'},
 {'code': '601939', 'name': '建设银行', 'ind2': '银行'},
 {'code': '601988', 'name': '中国银行', 'ind2': '银行'},
 {'code': '601288', 'name': '农业银行', 'ind2': '银行'},
]}

# === 全球市场（财新/央广/36kr 11-19~11-20）===
ad['global'] = {
 'spx': {'close': None, 'pct': -2.02, 'date': '2026-11-19（财新，收盘点位未获取）'},
 'dji': {'close': None, 'pct': -2.19, 'date': '2026-11-19（财新）'},
 'ixic': {'close': None, 'pct': -2.25, 'date': '2026-11-19（财新）'},
 'hsi': {'close': 22421.09, 'pct': -1.84, 'date': '2026-11-20（腾讯快照16:01，收盘）'},
 'nk225': {'close': 56436.65, 'pct': -5.06, 'date': '2026-11-20（财新收盘）'},
 'kospi': {'close': 4869.96, 'pct': -5.21, 'date': '2026-11-20（财新收盘，创1月16日以来最低）'},
 'twii': {'close': None, 'pct': None, 'date': None},
 'gold': {'close': 3727.8, 'pct': -3.53, 'date': '2026-11-19 22:30（央广；现货白银/黄金期货均跌超4%，现货金最低3719美元创14个月新低）'},
 'wti': {'close': 82.87, 'pct': -3.65, 'date': '2026-11-19 22:30（央广，近三个月低点）'},
 'brent': {'close': 91.44, 'pct': -1.83, 'date': '2026-11-19 22:30（央广）'},
 'dxy': {'close': None, 'pct': None, 'date': '2026-11-20未获取（11-18前值103.78）'},
}

# === 涨停池汇总 ===
ad['zt_pool'] = {
 'zt_count': 28,
 'zt_count_source': '财联社收盘定版（28股涨停、连板股3只、7股封板未遂、封板率80%，不含ST/退市）；东财15:34涨停池28:58、炸板10只（炸板率26.32%）系池子口径差异，双源披露',
 'dt_count': 58,
 'lianban_count': 3,
 'lianban_max': 4,
 'lianban_source': '严格口径：同花顺涨停池两日交集=真视通/盛剑科技/中京电子，与财联社收盘定版完全一致；昨日连板6只（3只3板+3只2板）→今日3只晋级，晋级率50%；3板断层；九阳股份14:10再度触及跌停',
}

# === 题材与风格 ===
ad['theme'] = [
 {'name': '银行/红利护盘', 'change': None, 'note': '四大行（工/建/中/农）股价创历史新高，上证50尾盘逆势翻红+0.45%，沪深300仅跌0.76%；银行/保险/石油天然气/电信为盘面仅有的上涨方向'},
 {'name': '半导体/AI算力崩塌', 'change': None, 'note': '电子主力净流出130.3亿居31个一级行业之首，半导体二级-109.5亿、数字芯片设计-63.2亿；隔夜费半-2.41%（盘初一度+4.7%）、台积电收紧对华先进制程订单、AMD遭做空、Anthropic史上最大IPO抽血流动性'},
 {'name': 'PCB唯一承接', 'change': None, 'note': '印制电路板+20.4亿、元件+18.7亿二级净流入前二；满坤科技、中京电子（2连板）、澳弘电子、超声电子、骏亚科技涨停'},
 {'name': '农业/避险', 'change': None, 'note': '金新农、万向德农涨停，农林牧渔+2.3亿一级净流入第一；美容护理+1.5亿'},
 {'name': '连板高度', 'change': None, 'note': '真视通4板（华为算力）、盛剑科技4板（半导体设备）并列空间板，中京电子2板，3板断层，25只首板'},
]
ad['market_style'] = '全球"黑色星期五"：隔夜美股三指跌超2%+日韩股市暴跌逾5%，沪指放量失守3550、3500点失而复得；科技全线退潮仅PCB承接，四大行历史新高护盘，超5200股下跌的真实冰点'

ad['index'] = {'sh_close': 3533.79, 'sh_change_pct': -1.23, 'sz_close': 10256.39, 'sz_change_pct': -3.09, 'cy_close': 2212.13, 'cy_change_pct': -3.54}
ad['volume'] = {'total_turnover': 14222, 'total_turnover_prev': 13051, 'turnover_change': 1171, 'up_count': None, 'down_count': 5200}
ad['kpi'] = {'max_lianban': 4}
ad['date'] = DATE
ad['weekday'] = '周五'
ad['is_trading_day'] = True
ad['has_review'] = True
ad['generated_at'] = '2026-11-20 16:40 (手动更新，管线故障降级；连板经同花顺两日交集+财联社收盘定版双源核验)'

json.dump(ad, open(AD, 'w'), ensure_ascii=False)
print('data updated for', DATE)
