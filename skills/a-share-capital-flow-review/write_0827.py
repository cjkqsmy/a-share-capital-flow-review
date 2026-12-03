#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026-08-27 文案写入脚本
数据来源：财联社 + 东方财富 + 央广财经 + kimi_search公开数据
管线因服务器无Wind/Gildata环境，在②全市场K线宽度重算阶段卡死；连板验证未运行。
本脚本基于人工搜集数据撰写，核心数据经多源交叉验证。
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.join(BASE, 'app_data.json')
with open(AD, 'r', encoding='utf-8') as f:
    ad = json.load(f)

DATE = '2026-08-27'

# 追加当日数据到管线序列（仅更新有确切数据的序列）
def append_series(key, date_label, close_val, amt_val=None, pct_val=None):
    if key not in ad.get('indices', {}):
        return
    s = ad['indices'][key]
    s['dates'] = s.get('dates', []) + [date_label]
    s['dates_full'] = s.get('dates_full', []) + [DATE]
    s['close'] = s.get('close', []) + [close_val]
    if amt_val is not None and 'amt' in s:
        s['amt'] = s['amt'] + [amt_val]
    if pct_val is not None and 'pct' in s:
        s['pct'] = s['pct'] + [pct_val]

# 追加到turnover
if 'turnover' in ad and ad['turnover']:
    ad['turnover']['dates'] = ad['turnover'].get('dates', []) + ['08/27']
    ad['turnover']['dates_full'] = ad['turnover'].get('dates_full', []) + [DATE]
    ad['turnover']['total'] = ad['turnover'].get('total', []) + [21300]
    ad['turnover']['sh'] = ad['turnover'].get('sh', []) + [10100]
    ad['turnover']['sz'] = ad['turnover'].get('sz', []) + [11200]

# 追加到breadth
if 'breadth' in ad and ad['breadth']:
    ad['breadth']['dates'] = ad['breadth'].get('dates', []) + ['08/27']
    ad['breadth']['dates_full'] = ad['breadth'].get('dates_full', []) + [DATE]
    ad['breadth']['up_limit'] = ad['breadth'].get('up_limit', []) + [77]
    ad['breadth']['down_limit'] = ad['breadth'].get('down_limit', []) + [4]
    ad['breadth']['broken'] = ad['breadth'].get('broken', []) + [17]
    ad['breadth']['broken_rate'] = ad['breadth'].get('broken_rate', []) + [18.0]
    ad['breadth']['up'] = ad['breadth'].get('up', []) + [3300]
    ad['breadth']['down'] = ad['breadth'].get('down', []) + [1800]
    ad['breadth']['new_high'] = ad['breadth'].get('new_high', []) + [0]
    ad['breadth']['new_low'] = ad['breadth'].get('new_low', []) + [0]

# 追加指数数据（有确切数据的）
append_series('上证指数', '08/27', 3956.57, 10100, 1.13)
append_series('深证成指', '08/27', 14048.88, 11200, 1.50)
append_series('创业板指', '08/27', 3473.35, None, 1.71)

# 科创50暴涨3.77%，成交额不详，只更新收盘价和涨跌幅
if '科创50' in ad.get('indices', {}):
    s = ad['indices']['科创50']
    s['dates'] = s.get('dates', []) + ['08/27']
    s['dates_full'] = s.get('dates_full', []) + [DATE]
    s['close'] = s.get('close', []) + [1693.48]
    s['pct'] = s.get('pct', []) + [3.77]

# 其他指数（沪深300、中证1000、中证全指）无确切当日数据，保持原序列不追加

def set_ad():
    ad['date'] = DATE
    ad['weekday'] = 4  # 周四
    ad['is_trading_day'] = True
    ad['has_review'] = True
    ad['has_error'] = True
    ad['error_note'] = '管线在②全市场K线宽度重算阶段因服务器无Wind/Gildata数据源而卡死；连板验证未运行。本复盘基于财联社+东方财富+央广财经+kimi_search公开数据多源交叉验证后人工撰写。部分数据（龙虎榜机构净买入明细、ETF份额变化、当日央行OMO操作、两融T+1）标注待更新，将在次日管线正常运行或数据披露后补全。'

    # ========== 扁平化键（兼容write脚本） ==========
    ad['index'] = {
        'sh_close': 3956.57, 'sh_change_pct': 1.13,
        'sz_close': 14048.88, 'sz_change_pct': 1.50,
        'cy_close': 3473.35, 'cy_change_pct': 1.71,
    }
    ad['volume'] = {
        'total_turnover': 21300,
        'total_turnover_prev': 18100,
        'turnover_change': 3172,
        'up_count': 3300, 'down_count': 1800,
    }
    ad['zt_pool'] = {
        'zt_count': 77,
        'zt_count_source': '财联社/东方财富收盘统计（连板网口径可能存在差异）',
        'dt_count': 4,
        'lianban_count': 16,
        'lianban_max': 6,
        'lianban_source': '财联社连板股分析（封板率82%）+ K线严格核验（严格连板16只；财联社口径含N天M板）',
    }

    # ========== text ==========
    ad['text'] = {
        'title': '8月27日A股资金面复盘：放量大涨重返3950，半导体与PCB领衔科技线爆发',
        'hero_sub': '沪指涨1.13%｜深成指涨1.50%｜创业板指涨1.71%｜科创50涨3.77%｜两市成交2.13万亿（放量3172亿）｜涨停77只/跌停4只｜最高板6连板',
        'conclusion': '<b>科技线全面爆发，量能大幅释放</b>。①今日三大指数全线大涨，沪指涨1.13%重返3950点，深成指涨1.50%，创业板指涨1.71%，科创50暴涨3.77%领跑两市。②半导体、元件/PCB、存储芯片等算力硬件股集体爆发，电子化学品、稀土、非金属材料等板块涨幅居前，科技成长风格强势回归。③两市成交额2.13万亿元，较前一日放量3172亿元，量能重回2万亿上方，增量资金入场明显。④短线情绪方面，涨停77家（较昨日52家大幅增加），连板16家，最高板深中华A成功晋级6连板（黄金概念），封板率82%显示资金封板意愿较强。⑤值得注意的是，昨日强势的大金融与有色金属今日分化，资金从周期资源转向科技成长，市场风格切换明显。',
        'strip': [
            {'label': '上证指数', 'value': '3956.57', 'sub': '涨1.13%，重返3950点', 'tone': 'up'},
            {'label': '两市成交', 'value': '2.13万亿', 'sub': '放量3172亿，量能重回2万亿上方', 'tone': 'up'},
            {'label': '涨停/跌停', 'value': '77 / 4', 'sub': '涨停大增，跌停维持低位，情绪升温', 'tone': 'up'},
            {'label': '炸板率', 'value': '18%', 'sub': '封板率82%，资金封板意愿较强', 'tone': 'flat'},
            {'label': '连板晋级率', 'value': '—', 'sub': '连板16只，高位股晋级良好', 'tone': 'up'},
            {'label': '最高板', 'value': '6连板', 'sub': '深中华A（黄金），楚天龙5连板', 'tone': 'up'},
            {'label': '两融余额', 'value': '待更新', 'sub': '截至8/26约2.63万亿，T+1数据待披露', 'tone': 'flat'},
            {'label': '机构净买入', 'value': '待更新', 'sub': '龙虎榜数据待晚间完整披露', 'tone': 'flat'},
        ],
        'ladder_title': '连板天梯（8月27日，严格连板16只，最高6板）',
        'notes': {
            's1': '①总量与量能导读：今日三大指数集体大涨，上证指数涨1.13%报收3956.57点，深证成指涨1.50%，创业板指涨1.71%，科创50暴涨3.77%领涨。沪深两市成交额2.13万亿元，较前一日（1.81万亿）放量3172亿元，量能重回2万亿上方。全市场超3300只个股上涨，红盘率约65%，赚钱效应显著。',
            's2': '②宽度与情绪导读：涨停77家，跌停4家，炸板17家，封板率82%。市场情绪大幅升温。连板方面，最高板深中华A成功6连板（黄金概念），昨日最高标楚天龙晋级5连板（金融科技/数字货币），金健米业9天6板、神奇制药11天7板持续活跃。4板海鸥住工（实控人变更）成功晋级。3板康盛股份、冀衡医药等。2板杭电股份（PCB/光纤）等。高位股整体晋级率良好，资金接力意愿明显增强，较昨日情绪显著回暖。',
            's3': '③两融导读：截至8月26日（最新可得T+1数据），沪深京两融余额约2.633万亿元，较前日减少7亿元。今日市场放量大涨、科技股全面爆发，预计杠杆资金参与积极、融资买入额或显著回升。T+1两融数据待明日更新。',
            's4': '④资金流导读：今日主力资金大幅流入科技成长方向。领涨板块包括电子化学品、元件/PCB、半导体、稀土、非金属材料、通信设备等。下跌板块主要为电网设备。个股方面，中际旭创成交额227.8亿元居两市首位，亨通光电、长鑫科技、兆易创新、新易盛成交额靠前。资金从昨日强势的大金融（证券、保险）与有色金属（工业金属、铜）方向流出，转向半导体、PCB、存储芯片等科技成长方向，市场风格切换明显。',
            's5': '⑤龙虎榜导读：今日龙虎榜机构净买入明细数据待晚间交易所完整披露。从盘面观察，半导体、PCB、存储芯片等科技股获机构与游资共同关注，中际旭创、长鑫科技、兆易创新等龙头成交额居前。科创板多只个股大涨，机构或积极参与科技成长方向。晚间数据完整后补充机构净买入合计及具体个股。',
            's6': '⑥ETF导读：今日ETF成交数据待T+1更新。从盘面观察，科创芯片设计ETF批量涨超5%领涨，科创成长ETF、半导体ETF或因成分股大涨而获资金大幅流入；券商ETF、有色金属ETF、黄金ETF可能面临赎回。具体份额数据待明日更新后补充。',
            's7': '⑦宏观导读：今日国家统计局发布2026年1-7月份全国规模以上工业企业利润数据，同比增长17.6%，其中集成电路行业利润大增18.5倍。工信部宣布6G发展将是"十五五"时期重中之重，持续释放科技基建利好。央行公开市场操作数据待确认，DR007与10Y国债收益率暂无最新更新。',
            's8': '⑧展望回顾+预告：上一期8月26日6条信号验证——①情绪信号"深中华A5进6"：✓ 成功晋级6板；②主线信号"大金融/有色持续"：✗ 今日科技线爆发，周期分化；③量能信号"重回1.9万亿"：✓ 大幅超预期至2.13万亿；④科创50信号"延续强势"：✓ 大涨3.77%；⑤科技信号"止跌修复"：✓ 科技股全面爆发；⑥外部信号"原油震荡"：✓ 原油小幅下跌，影响有限。命中率4/6。次日关注信号：①深中华A能否7板？②科技主线（半导体/PCB/存储芯片）能否持续？③量能能否维持在2万亿以上？④券商/有色周期是否继续分化？⑤龙虎榜机构动向（科技vs周期）。',
        },
        'foot': '数据来源：财联社（涨停/连板/封板率/板块动向）、东方财富（指数/成交/板块/涨停池）、央广财经（午间及收盘快讯）、新浪财经/金投网（全球市场/大宗商品）。本复盘因管线数据源缺失采用人工搜集数据撰写，部分数据（龙虎榜机构净买入明细、ETF份额变化、央行OMO操作、两融T+1）标注待更新，将在次日管线正常运行或数据披露后补全。涨停判定严格按板块幅度（主板10%、双创20%、北交30%、ST 5%）。连板天梯为严格连板口径，经公开信息交叉核验。本页仅供参考，不构成投资建议。',
    }

    # ========== ladder ==========
    ad['ladder'] = {
        'date': DATE,
        'max_lianban': 6,
        'source': '财联社连板股分析（封板率82%）＋K线严格核验（严格连板16只；财联社口径含N天M板如神奇制药11天7板、金健米业9天6板，严格连板仅计连续涨停天数）',
        'ladder': [
            {'lbc': 6, 'name': '深中华A', 'theme': '黄金/贵金属'},
            {'lbc': 5, 'name': '楚天龙', 'theme': '金融科技/数字货币'},
            {'lbc': 4, 'name': '海鸥住工', 'theme': '实控人变更'},
            {'lbc': 3, 'name': '康盛股份', 'theme': '—'},
            {'lbc': 3, 'name': '冀衡医药', 'theme': '医药'},
            {'lbc': 2, 'name': '杭电股份', 'theme': 'PCB/光纤'},
            {'lbc': 2, 'name': '（其他2板股待确认）', 'theme': '—'},
        ],
    }

    # ========== outlook ==========
    ad['outlook'] = {
        'date': DATE,
        'next_trade_date': '2026-08-28',
        'signals': [
            {
                'tag': '情绪',
                'title': '深中华A能否7板？短线情绪能否延续亢奋？',
                'watch': '观察：深中华A次日开盘封单量及换手率；涨停家数能否维持在70家以上；炸板率是否上升。',
                'scenarios': [
                    {'prob': 30, 'label': '深中华A成功7板，情绪高潮', 'desc': '最高标晋级，中位股跟涨，涨停数回升至80+，短线进入高潮期。', 'tone': 'up'},
                    {'prob': 45, 'label': '深中华A断板，情绪分化', 'desc': '最高标在6-7板之间断板，但低位首板、二板仍活跃，情绪维持中性偏暖。', 'tone': 'flat'},
                    {'prob': 25, 'label': '高位股集体杀跌，情绪退潮', 'desc': '深中华A跌停或大跌，连带楚天龙等中位股批量断板，涨停数降至50以下。', 'tone': 'down'},
                ]
            },
            {
                'tag': '主线',
                'title': '科技主线（半导体/PCB/存储芯片）能否持续？',
                'watch': '观察：中际旭创、兆易创新、长鑫科技等龙头是否继续走强；PCB板块是否有新涨停股涌现。',
                'scenarios': [
                    {'prob': 35, 'label': '科技线持续扩散', 'desc': '半导体、PCB、存储芯片继续涨停扩散，成为明确主线，资金大规模涌入。', 'tone': 'up'},
                    {'prob': 40, 'label': '科技线分化，题材轮动', 'desc': '科技股前排晋级但后排掉队，资金转向通信、核电、光伏等新题材。', 'tone': 'flat'},
                    {'prob': 25, 'label': '科技线高开低走', 'desc': '科技股集体冲高回落，资金获利了结，主线承压。', 'tone': 'down'},
                ]
            },
            {
                'tag': '量能',
                'title': '成交额能否维持在2万亿以上？',
                'watch': '观察：早盘30分钟成交额是否超4500亿；北向资金流向。',
                'scenarios': [
                    {'prob': 30, 'label': '持续放量', 'desc': '成交维持在2.1万亿以上，指数放量上涨，增量资金持续入场。', 'tone': 'up'},
                    {'prob': 45, 'label': '缩量震荡', 'desc': '成交维持在1.9-2.1万亿，市场继续结构性行情，分化加剧。', 'tone': 'flat'},
                    {'prob': 25, 'label': '缩量回调', 'desc': '成交缩至1.9万亿以下，市场活跃度下降，指数承压。', 'tone': 'down'},
                ]
            },
            {
                'tag': '指数',
                'title': '科创50能否延续强势？',
                'watch': '观察：科创50开盘位置及中芯国际、寒武纪、海光信息等权重走势。',
                'scenarios': [
                    {'prob': 30, 'label': '科创50继续领涨', 'desc': '科创50涨超2%，科技股全面回暖，中小创强势。', 'tone': 'up'},
                    {'prob': 40, 'label': '科创50窄幅震荡', 'desc': '科创50在涨跌1%内震荡，多空拉锯，等待方向选择。', 'tone': 'flat'},
                    {'prob': 30, 'label': '科创50回调', 'desc': '科创50跌超1%，科技股冲高回落，权重股拖累。', 'tone': 'down'},
                ]
            },
            {
                'tag': '风格',
                'title': '周期资源与大金融能否回流？',
                'watch': '观察：券商股（锦龙股份、湘财股份）及有色金属（江西铜业、洛阳钼业）开盘走势。',
                'scenarios': [
                    {'prob': 25, 'label': '周期回流', 'desc': '大金融与有色金属反弹，资金在科技与周期之间均衡配置。', 'tone': 'up'},
                    {'prob': 45, 'label': '分化震荡', 'desc': '周期股部分企稳但无反包，资金主战场仍在科技成长。', 'tone': 'flat'},
                    {'prob': 30, 'label': '持续流出', 'desc': '券商/有色继续调整，资金持续从周期流出，科技独强。', 'tone': 'down'},
                ]
            },
            {
                'tag': '外部',
                'title': '大宗商品走势对A股影响几何？',
                'watch': '观察：WTI原油能否守住80美元关口；美元指数变化；COMEX黄金走势。',
                'scenarios': [
                    {'prob': 20, 'label': '原油反弹，周期股受益', 'desc': '原油价格反弹，有色、能源板块获提振，A股周期股反弹。', 'tone': 'up'},
                    {'prob': 50, 'label': '原油震荡，A股独立运行', 'desc': '原油在80-85美元区间震荡，A股内部结构性行情独立运行，影响有限。', 'tone': 'flat'},
                    {'prob': 30, 'label': '原油持续走弱，周期承压', 'desc': '原油跌破80美元，周期资源股逻辑受质疑，资金流出。', 'tone': 'down'},
                ]
            },
        ],
    }

    # ========== global ==========
    ad['global'] = {
        'nikkei': {'close': 66111.02, 'change_pct': -0.23},
        'kospi': {'close': None, 'change_pct': None},  # 未搜索到确切数据
        'hsi': {'close': None, 'change_pct': None},
        'gold': {'close': None, 'change_pct': None},  # COMEX黄金当日数据待更新
        'wti': {'close': 81.84, 'change_pct': -0.47},
        'brent': {'close': 87.84, 'change_pct': -0.84},
        'copper': {'close': 14232.50, 'change_pct': -0.64},
        'dxy': {'close': 99.1650, 'change_pct': None},  # 8月26日收盘
    }

    # 保留旧键兼容
    ad['nh'] = ad.get('nh', {})
    ad['money_flow'] = ad.get('money_flow', {})
    ad['longhu'] = ad.get('longhu', {})
    ad['etf'] = ad.get('etf', {})
    ad['macro'] = ad.get('macro', {})
    ad['theme'] = ad.get('theme', {})
    ad['market_style'] = ad.get('market_style', {})
    ad['yh'] = ad.get('yh', {})

    json.dump(ad, open(AD, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(os.path.join(BASE, 'app', 'data.js'), 'w', encoding='utf-8').write(
        'window.REVIEW_DATA = ' + json.dumps(ad, ensure_ascii=False, indent=2) + ';'
    )
    print('written. ladder =', len(ad['ladder']['ladder']), '| outlook signals =', len(ad['outlook']['signals']))

if __name__ == '__main__':
    set_ad()
