#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股资金面每日复盘 · 数据管线（可移植版 v3.0-portable）
用法: python3 review_pipeline.py YYYY-MM-DD

与 Kimi 环境专用版的区别：数据源全部走适配层，按优先级自动降级——
  ① 指数: Wind → 新浪K线(收盘价) + 新浪全A合计(成交额，口径见日志)
  ③ 两融: Wind → 东方财富 datacenter RPTA_RZRQ_LSHJ（元→亿；与交易所口径差约0.3%）
  ④ 资金流: Wind(申万) → 东财 push2 行业板块（东财行业口径，L1/L2 同源填充）
  ⑤ 龙虎榜: 东财 datacenter（公开，两环境一致）
  ⑥ ETF: Wind(份额) → 腾讯行情(仅当日成交额；份额冻结保留旧值)
  ⑦ 宏观: Gildata(DR007/10Y/OMO) → 无公开兜底，跳过保留旧值
  ② 宽度/连板/历史新高名单: 新浪+同花顺（公开，两环境一致）；申万二级行业仅 Wind 可用，否则 ind2='—'
redo 模式：重跑当日时取数失败(None)的字段保留旧值不覆盖。
环境变量 REVIEW_NO_VENDOR=1 可强制禁用 Wind/Gildata（用于可移植性测试）。
目录约定：app_data.json 与脚本同目录（缺失时自动从 app_data.seed.json 复制），网页在 ./app/。
"""
import sys, os, re, json, time, subprocess, ast, shutil
from datetime import datetime, timedelta
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd
import requests

BASE = os.path.dirname(os.path.abspath(__file__))
APP_DATA = os.path.join(BASE, 'app_data.json')
SEED = os.path.join(BASE, 'app_data.seed.json')
DATA_JS = os.path.join(BASE, 'app', 'data.js')
WORK = '/tmp/review_work'
WIND_DIR = '/app/.agents/plugins/wind-allskill/skills/wind-mcp-skill'
GILDATA_DIR = '/app/.agents/plugins/gildata-aifinmarket'
os.makedirs(WORK, exist_ok=True)

if not os.path.exists(APP_DATA) and os.path.exists(SEED):
    shutil.copy(SEED, APP_DATA)

NO_VENDOR = os.environ.get('REVIEW_NO_VENDOR') == '1'
HAVE_WIND = (not NO_VENDOR) and os.path.exists(os.path.join(WIND_DIR, 'scripts', 'cli.mjs'))
HAVE_GIL = (not NO_VENDOR) and os.path.exists(os.path.join(GILDATA_DIR, 'scripts', 'gildata_tool.py'))

DATE = sys.argv[1]                      # YYYY-MM-DD
DT = DATE.replace('-', '')
TARGET = int(DT)
Y, M, D0 = int(DATE[:4]), int(DATE[5:7]), int(DATE[8:10])
DSTR = f'{Y}年{M}月{D0}日'

H_WEB = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
H_10JQKA = {**H_WEB, 'Referer': 'https://stockpage.10jqka.com.cn/'}
H_SINA = {**H_WEB, 'Referer': 'https://finance.sina.com.cn'}
H_EM = {**H_WEB, 'Referer': 'https://data.eastmoney.com/'}
H_QQ = {**H_WEB, 'Referer': 'https://gu.qq.com/'}

log = lambda *a: print(f'[{datetime.now():%H:%M:%S}]', *a, flush=True)
dshort = lambda d: d[5:].replace('-', '/')
log(f'数据源: Wind={"有" if HAVE_WIND else "无"} Gildata={"有" if HAVE_GIL else "无"}')

# ---------- Wind（长退避，完整数据走 notice 里的 CSV） ----------
def wind_call(server, tool, params, max_minutes=20):
    if not HAVE_WIND: return None
    t0, waits, i = time.time(), [15, 30, 45, 60], 0
    while time.time() - t0 < max_minutes * 60:
        p = subprocess.run(['node', 'scripts/cli.mjs', 'call', server, tool,
                            json.dumps(params, ensure_ascii=False)],
                           cwd=WIND_DIR, capture_output=True, text=True, timeout=180)
        out = p.stdout.strip()
        if 'is_success' in out and 'Too many requests' not in out:
            return out
        if 'Too many requests' not in out:
            log('WIND FAIL', tool, out[:160]); return None
        time.sleep(waits[min(i, 3)]); i += 1
    log('WIND TIMEOUT', tool); return None

def wind_csv(raw):
    try:
        outer = json.loads(raw)
        d1 = ast.literal_eval(outer['content'][0]['text'])
        j = json.loads(d1['text'])
        m = re.search(r'(/home/kimi/[^\s]+\.csv)', j.get('notice', ''))
        return m.group(1) if m else j.get('data_preview')
    except Exception:
        return None

def wind_analytics(question):
    raw = wind_call('analytics_data', 'get_financial_data', {'question': question})
    return wind_csv(raw) if raw else None

# ---------- ① 指数 ----------
IDX = {'中证全指': '000985.CSI', '上证指数': '000001.SH', '创业板指': '399006.SZ',
       '科创50': '科创50', '沪深300': '000300.SH', '中证1000': '000852.SH', '深证成指': '399001.SZ'}
# 新浪代码映射（公开兜底；科创50=sh000688 指数，与个股 688xxx 不冲突）
IDX_SINA = {'中证全指': 'sh000985', '上证指数': 'sh000001', '创业板指': 'sz399006',
            '科创50': 'sh000688', '沪深300': 'sh000300', '中证1000': 'sh000852', '深证成指': 'sz399001'}

def fetch_index(code, begin, end):
    raw = wind_call('index_data', 'get_index_kline', {'windcode': code, 'begin_date': begin, 'end_date': end})
    if raw is None: return None
    p = wind_csv(raw)
    if p is None or not str(p).endswith('.csv'): return None
    return pd.read_csv(p).sort_values('trade_date')

def fetch_index_sina(sym):
    """新浪指数日K兜底：返回 [(date, close)]，无成交额。注意 sh000985(中证全指) 数据停在2016年，不可用"""
    url = (f'https://quotes.sina.cn/cn/api/json_v2.php/CN_MarketDataService.getKLineData'
           f'?symbol={sym}&scale=240&ma=no&datalen=15')
    arr = json.loads(requests.get(url, headers=H_SINA, timeout=20).text)
    return [(r['day'], float(r['close'])) for r in arr]

IDX_QQ = {'中证全指': 'sh000985', '上证指数': 'sh000001', '创业板指': 'sz399006',
          '科创50': 'sh000688', '沪深300': 'sh000300', '中证1000': 'sh000852', '深证成指': 'sz399001'}

def fetch_index_qq():
    """腾讯指数快照兜底（推荐）：一次批量取全部指数收盘价+成交额(亿元)，口径与交易所/Wind一致。
    返回 {指数名: (close, amt亿)}。盘中/非交易日数据为最近交易日，调用方需自行核对日期。"""
    url = 'https://qt.gtimg.cn/q=' + ','.join(IDX_QQ.values())
    txt = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=20).text
    out = {}
    for name, sym in IDX_QQ.items():
        m = re.search(rf'v_{sym}="([^"]+)"', txt)
        if not m: continue
        f = m.group(1).split('~')
        if len(f) > 38 and f[3] and f[37]:
            qdate = f[30][:8] if len(f) > 30 and f[30] else ''   # 快照日期 yyyymmdd
            out[name] = (round(float(f[3]), 2), round(float(f[37]) / 1e4, 0), qdate)
    return out

# ---------- ② 全市场K线宽度 ----------
def fetch_universe():
    uni = []
    for page in range(1, 60):
        url = ("http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/"
               f"Market_Center.getHQNodeData?page={page}&num=100&sort=symbol&asc=1&node=hs_a&_s_r_a=init")
        arr = None
        for a in range(8):
            try:
                r = requests.get(url, headers=H_SINA, timeout=20)
                if r.status_code == 200 and r.text.lstrip().startswith('['):
                    arr = json.loads(r.text)
                    break
            except Exception:
                pass
            print(f'  universe p{page} 限流/失败，第{a+1}次重试 (sleep 20s)', flush=True)
            time.sleep(20)
        if arr is None:
            raise RuntimeError(f'universe page {page} 重试8次仍失败，疑似IP被限流，请稍后重跑')
        if not arr: break
        uni.extend(arr)
        if len(arr) < 100: break
        time.sleep(0.6)
    return uni

def fetch_kline(sym):
    url = f'https://d.10jqka.com.cn/v6/line/hs_{sym[2:]}/01/last1800.js'
    for a in range(3):
        try:
            t = requests.get(url, headers=H_10JQKA, timeout=15).text
            j = json.loads(re.search(r'\((\{.*\})\)', t, re.S).group(1))
            out = []
            for r in j['data'].split(';'):
                f = r.split(',')
                if len(f) >= 5: out.append((int(f[0]), *map(float, f[1:5])))
            arr = np.array(out, dtype=np.float64)
            return sym, (arr[:, 0].astype(np.int32), arr[:, 1:].astype(np.float32))  # 日期必须 int32！
        except Exception:
            time.sleep(1.5 * (a + 1))
    return sym, None

def board_limit(sym):
    c = sym[2:]
    if sym.startswith('bj'): return 0.30
    if c.startswith('68') or c.startswith('30'): return 0.20
    return 0.10

def compute_breadth(klines, names):
    dates_all = sorted({int(d) for v in klines.values() for d in v[0]})
    dates_all = [d for d in dates_all if d >= 20260101]
    didx = {d: i for i, d in enumerate(dates_all)}
    n = len(dates_all)
    up = np.zeros(n, np.int32); dn = np.zeros(n, np.int32); br = np.zeros(n, np.int32)
    nh = np.zeros(n, np.int32); nl = np.zeros(n, np.int32)
    up_a = np.zeros(n, np.int32); dn_a = np.zeros(n, np.int32)
    for sym, (darr, ohlc) in klines.items():
        is_st = ('ST' in names.get(sym, '').upper()) or ('退' in names.get(sym, ''))
        lim = board_limit(sym)
        d = darr.astype(int)
        h_, l, c = ohlc[:, 1], ohlc[:, 2], ohlc[:, 3]
        prev = np.concatenate([[np.nan], c[:-1]])
        with np.errstate(divide='ignore', invalid='ignore'):
            pct = c / prev - 1; hi_pct = h_ / prev - 1
            is_up = (pct >= lim - 0.003) & (np.abs(c - h_) / c < 0.002)
            is_dn = (pct <= -(lim - 0.003)) & (np.abs(c - l) / c < 0.002)
            is_br = (hi_pct >= lim - 0.001) & (c / h_ < 0.998) & ~is_up
        cmax = np.maximum.accumulate(c); cmin = np.minimum.accumulate(c)
        is_nh = c > np.concatenate([[np.inf], cmax[:-1]])
        is_nl = c < np.concatenate([[np.inf], cmin[:-1]])
        ii = np.array([didx.get(x, -1) for x in d]); v = ii >= 0; ii = ii[v]
        if not is_st:
            up[ii] += is_up[v]; dn[ii] += is_dn[v]; br[ii] += is_br[v]
            nh[ii] += is_nh[v]; nl[ii] += is_nl[v]
        up_a[ii] += is_up[v]; dn_a[ii] += is_dn[v]
    row = lambda arr: {str(d): int(arr[i]) for d, i in didx.items()}
    return {'dates_all': dates_all, 'up': row(up), 'dn': row(dn), 'br': row(br),
            'nh': row(nh), 'nl': row(nl), 'up_all': row(up_a), 'dn_all': row(dn_a)}

# ---------- ⑤ 龙虎榜（东财三表重算，公开接口） ----------
def em_table(report, date, extra_flt=''):
    flt = f"(TRADE_DATE>='{date}')(TRADE_DATE<='{date}')" + extra_flt  # 括号连接，写 and 会静默空表
    rows, page = [], 1
    while True:
        url = (f"https://datacenter-web.eastmoney.com/api/data/v1/get?reportName={report}&columns=ALL"
               f"&filter={requests.utils.quote(flt)}&pageNumber={page}&pageSize=500&source=WEB&client=WEB")
        j = requests.get(url, headers=H_EM, timeout=20).json()
        res = j.get('result') or {}
        rows.extend(res.get('data') or [])
        if page >= (res.get('pages') or 1): break
        page += 1; time.sleep(0.2)
    return rows

def lhb_inst(date):
    bill = em_table('RPT_DAILYBILLBOARD_DETAILS', date)
    buy = em_table('RPT_BILLBOARD_DAILYDETAILSBUY', date)
    sell = em_table('RPT_BILLBOARD_DAILYDETAILSSELL', date)
    name_of = {b['SECURITY_CODE']: b['SECURITY_NAME_ABBR'] for b in bill}
    ib, is_, meta = defaultdict(float), defaultdict(float), {}
    for r in buy:
        if r['OPERATEDEPT_NAME'] != '机构专用': continue
        k = (r['SECURITY_CODE'], r['TRADE_ID'])
        ib[k] += r['BUY'] or 0; meta[k] = (r['EXPLANATION'], r['ACCUM_AMOUNT'])
    for r in sell:
        if r['OPERATEDEPT_NAME'] != '机构专用': continue
        k = (r['SECURITY_CODE'], r['TRADE_ID'])
        is_[k] += r['SELL'] or 0
        meta[k] = (meta.get(k, (None, None))[0] or r['EXPLANATION'],
                   meta.get(k, (None, None))[1] or r['ACCUM_AMOUNT'])
    out = []
    day_net = 0.0
    for k in set(ib) | set(is_):
        code = k[0]
        if code.startswith(('11', '12')): continue          # 剔除可转债（11/12开头）
        expl, accum = meta.get(k, (None, None))
        net = ib.get(k, 0) - is_.get(k, 0)
        # 窗口识别：主板理由写“连续三个交易日”（中文数字），科创板写“连续3个交易日”（阿拉伯数字），必须兼容两种写法
        w3 = bool(re.search(r'连续[三3]个交易日', expl or ''))
        if not w3: day_net += net                           # 机构当日净买入合计（当日窗口全席位，剔3日窗口避免重复计）
        ratio = net / accum * 100 if accum else 0
        if net > 0 and ratio > 5: side = 'buy'              # 净买：当日/3日均>5%（对称口径；3日占比被稀释，10%门槛会漏掉大买单）
        elif net < 0 and ratio < -5: side = 'sell'
        else: continue
        out.append({'code': code, 'name': name_of.get(code, code), 'net': round(net / 1e4, 0),
                    'ratio': round(ratio, 2), 'window': '3日' if w3 else '当日',
                    'reason': expl, 'side': side})
    dedup = {}
    for x in out:
        kk = (x['code'], x['window'])                       # 同日同窗口多理由去重
        if kk not in dedup or abs(x['net']) > abs(dedup[kk]['net']): dedup[kk] = x
    res = list(dedup.values())
    return {'buy': sorted([x for x in res if x['side'] == 'buy'], key=lambda x: -x['net']),
            'sell': sorted([x for x in res if x['side'] == 'sell'], key=lambda x: x['net']),
            'billboard_total': len(bill),
            'inst_day_net': round(day_net / 1e8, 2)}        # 机构当日净买入合计，亿元

# ---------- ⑦ Gildata 宏观 ----------
def gildata_macro(query, fp):
    if not HAVE_GIL: return None
    subprocess.run(['python3', 'scripts/gildata_tool.py', 'call',
                    '--api-name', 'gildata_macro_industry_data',
                    '--params-json', json.dumps({'query': query, 'file_path': fp}, ensure_ascii=False)],
                   cwd=GILDATA_DIR, capture_output=True, text=True, timeout=180)
    if not os.path.exists(fp): return None
    md = pd.read_csv(fp)['table_markdown'].iloc[0]
    rows = []
    for line in md.strip().split('\n'):
        if line.startswith('|') and '---' not in line and '指标代码' not in line:
            rows.append([x.strip() for x in line.strip('|').split('|')])
    return pd.DataFrame(rows, columns=['code', 'name', 'freq', 'unit', 'value', 'date', 'src'])

def upsert(dates_full, vals, new_pairs):
    m = dict(zip(dates_full, vals))
    for d, v in new_pairs:
        if v is not None: m[d] = v
    ks = sorted(m)
    return ks, [m[k] for k in ks]

# ---------- 公开兜底：东财两融 / 东财行业资金流 / 腾讯ETF成交额 ----------
def fetch_margin_em(begin, end):
    """东财 RPTA_RZRQ_LSHJ：全市场两融历史（单位元，与交易所/Wind口径差约0.3%，T+1）"""
    rows = []
    page = 1
    flt = requests.utils.quote(f"(DIM_DATE>='{begin}')(DIM_DATE<='{end}')")
    while True:
        url = (f"https://datacenter-web.eastmoney.com/api/data/v1/get?reportName=RPTA_RZRQ_LSHJ&columns=ALL"
               f"&filter={flt}&pageNumber={page}&pageSize=50&sortColumns=DIM_DATE&sortTypes=1&source=WEB&client=WEB")
        j = requests.get(url, headers=H_EM, timeout=20).json()
        res = j.get('result') or {}
        rows.extend(res.get('data') or [])
        if page >= (res.get('pages') or 1): break
        page += 1; time.sleep(0.2)
    if not rows: return None
    return [(r['DIM_DATE'][:10], round(float(r['RZYE']) / 1e8, 0), round(float(r['RQYE']) / 1e8, 1))
            for r in rows]

def fetch_flow_em():
    """东财行业板块主力净流入（push2，部分网络/IP被限流；东财行业口径≠申万，作降级兜底）"""
    url = ('https://push2.eastmoney.com/api/qt/clist/get?fid=f62&po=1&pz=100&pn=1&np=1&fltt=2&invt=2'
           '&fs=m:90+t:2&fields=f12,f14,f62')
    j = requests.get(url, headers={**H_WEB, 'Referer': 'https://data.eastmoney.com/'}, timeout=20).json()
    arr = (j.get('data') or {}).get('diff') or []
    if not arr: return None
    rows = sorted(((r['f14'], float(r['f62']) / 1e8) for r in arr), key=lambda x: -x[1])
    top_in = [{'name': n, 'v': round(v, 2)} for n, v in rows if v > 0][:5]
    top_out = [{'name': n, 'v': round(v, 2)} for n, v in rows if v < 0][-5:][::-1]
    return top_in, top_out

def fetch_etf_amt_qq(code):
    """腾讯行情兜底 ETF 当日成交额（f[37]=成交额万元）"""
    mkt = 'sh' if code.startswith('5') else 'sz'
    t = requests.get(f'https://qt.gtimg.cn/q={mkt}{code}', headers=H_QQ, timeout=15).content.decode('gbk')
    f = t.split('="')[1].split('~')
    return round(float(f[37]) / 1e4, 2)

# ================= 主流程 =================
def main():
    ad = json.load(open(APP_DATA))
    summary = {'date': DATE, 'modules': {}}
    days_ago = lambda n: (datetime.strptime(DATE, '%Y-%m-%d') - timedelta(days=n))

    # ---- ① 指数 + 成交 ----
    log('① 指数/成交')
    begin = days_ago(10).strftime('%Y%m%d')
    amt_fallback_needed = False
    qq_idx = None
    for name, code in IDX.items():
        df = fetch_index(code, begin, DT)
        if df is not None and DATE in set(df['trade_date']):
            s = ad['indices'][name]
            row = df[df['trade_date'] == DATE].iloc[0]
            ks, s['close'] = upsert(s['dates_full'], s['close'], [(DATE, round(float(row['close']), 2))])
            _, s['amt'] = upsert(s['dates_full'], s['amt'], [(DATE, round(float(row['amt']) / 1e8, 0))])
            s['pct'] = [0] + [round((s['close'][i] / s['close'][i-1] - 1) * 100, 2) for i in range(1, len(s['close']))]
            s['dates_full'] = ks; s['dates'] = [dshort(d) for d in ks]
            continue
        # 公开兜底①：腾讯指数快照（收盘+成交额，口径与Wind一致）
        if qq_idx is None:
            try: qq_idx = fetch_index_qq()
            except Exception as e:
                qq_idx = {}; log(f'  腾讯指数快照不可用 ({e})')
        if qq_idx.get(name) and qq_idx[name][2] == DT:
            close, amt, _ = qq_idx[name]
            s = ad['indices'][name]
            ks, s['close'] = upsert(s['dates_full'], s['close'], [(DATE, close)])
            _, s['amt'] = upsert(s['dates_full'], s['amt'], [(DATE, amt)])
            s['pct'] = [0] + [round((s['close'][i] / s['close'][i-1] - 1) * 100, 2) for i in range(1, len(s['close']))]
            s['dates_full'] = ks; s['dates'] = [dshort(d) for d in ks]
            continue
        # 公开兜底②：新浪指数K线（仅收盘价；成交额走 ② 的全A合计）
        try:
            arr = fetch_index_sina(IDX_SINA[name])
            hit = [c for d, c in arr if d == DATE]
            if not hit: raise ValueError('无当日数据')
            s = ad['indices'][name]
            ks, s['close'] = upsert(s['dates_full'], s['close'], [(DATE, round(hit[0], 2))])
            _, s['amt'] = upsert(s['dates_full'], s['amt'], [(DATE, None)])   # 无成交额，保留旧值
            s['pct'] = [0] + [round((s['close'][i] / s['close'][i-1] - 1) * 100, 2) for i in range(1, len(s['close']))]
            s['dates_full'] = ks; s['dates'] = [dshort(d) for d in ks]
            amt_fallback_needed = True
        except Exception as e:
            log(f'  {name} 无当日数据，保留旧值 ({e})')
    if amt_fallback_needed:
        log('  指数成交额待 ② 用新浪全A合计回填（口径切换，约+0.6%）')
    amt_sh = dict(zip(ad['indices']['上证指数']['dates_full'], ad['indices']['上证指数']['amt']))
    amt_sz = dict(zip(ad['indices']['深证成指']['dates_full'], ad['indices']['深证成指']['amt']))
    common = sorted(d for d in set(amt_sh) & set(amt_sz)
                    if amt_sh[d] is not None and amt_sz[d] is not None)
    ad['turnover'] = {'dates_full': common, 'dates': [dshort(d) for d in common],
                      'total': [round(amt_sh[d] + amt_sz[d], 0) for d in common]}

    # ---- ② 宽度（全量重算，约2分钟）----
    log('② 全市场K线宽度重算')
    uni = fetch_universe()
    names = {u['symbol']: u['name'] for u in uni}
    if amt_fallback_needed:
        tot = round(sum(float(u.get('amount') or 0) for u in uni) / 1e8, 0)
        ks, ad['turnover']['total'] = upsert(ad['turnover']['dates_full'], ad['turnover']['total'], [(DATE, tot)])
        ad['turnover']['dates_full'] = ks; ad['turnover']['dates'] = [dshort(d) for d in ks]
        ad['turnover_src'] = 'sina_universe'
        log(f'  新浪全A成交额回填: {tot} 亿')
    else:
        ad['turnover_src'] = 'wind' if HAVE_WIND and not NO_VENDOR else 'tencent_quote'
    summary['modules']['turnover'] = ad['turnover']['total'][-1] if ad['turnover']['total'] else None
    klines, fails = {}, 0
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(fetch_kline, u['symbol']): u['symbol'] for u in uni}
        for fut in as_completed(futs):
            sym, dat = fut.result()
            if dat is not None and len(dat[0]): klines[sym] = dat
            else: fails += 1
    log(f'  klines {len(klines)} fails {fails}')
    patched = 0; fixed = 0                       # 同花顺滞后时以新浪当日 OHLC 补行（high 不能填 close，否则炸板漏计）
    for u in uni:
        sym = u['symbol']; trade = float(u['trade']); settle = float(u['settlement'])
        rows = klines.get(sym)
        if rows is None or trade <= 0 or settle <= 0: continue
        o_, h_, l_ = float(u.get('open') or 0), float(u.get('high') or 0), float(u.get('low') or 0)
        if h_ <= 0 or l_ <= 0: o_, h_, l_ = trade, trade, trade
        if rows[0][-1] < TARGET:
            klines[sym] = (np.append(rows[0], TARGET), np.vstack([rows[1], [o_, h_, l_, trade]]))
            patched += 1
        elif rows[0][-1] == TARGET and abs(float(rows[1][-1][3]) - trade) / trade > 0.002:
            # 同花顺当日行可能为盘中陈旧快照（收盘前缓存未刷新），与新浪收盘价偏差>0.2%时以新浪覆盖
            klines[sym] = (rows[0], np.vstack([rows[1][:-1], [o_, h_, l_, trade]]))
            fixed += 1
    log(f'  新浪补当日行 {patched} 覆盖陈旧当日行 {fixed}')
    B = compute_breadth(klines, names)
    bd = [d for d in B['dates_all'] if d >= 20260401]
    ad['breadth'] = {
        'dates': [f"{str(d)[4:6]}/{str(d)[6:8]}" for d in bd],
        'dates_full': [f"{str(d)[:4]}-{str(d)[4:6]}-{str(d)[6:8]}" for d in bd],
        'up_limit': [B['up'][str(d)] for d in bd], 'down_limit': [B['dn'][str(d)] for d in bd],
        'up_limit_all': [B['up_all'][str(d)] for d in bd], 'down_limit_all': [B['dn_all'][str(d)] for d in bd],
        'broken': [B['br'][str(d)] for d in bd],
        'broken_rate': [round(B['br'][str(d)] / (B['up'][str(d)] + B['br'][str(d)]) * 100, 1)
                        if B['up'][str(d)] + B['br'][str(d)] > 0 else 0.0 for d in bd],
        'new_high': [B['nh'][str(d)] for d in bd], 'new_low': [B['nl'][str(d)] for d in bd]}
    summary['modules']['breadth'] = {k: ad['breadth'][k][-1] for k in
        ['up_limit', 'down_limit', 'broken', 'broken_rate', 'new_high', 'new_low', 'up_limit_all', 'down_limit_all']}

    # ---- ②b 历史新高个股名单（收盘价创 last1800 前复权窗口新高，剔ST/退；申万二级行业仅 Wind 可用）----
    nh_rows = []
    for sym, (darr, ohlc) in klines.items():
        nm = names.get(sym, '')
        if ('ST' in nm.upper()) or ('退' in nm): continue
        if len(darr) < 2 or int(darr[-1]) != TARGET: continue
        c = ohlc[:, 3].astype(float)
        if c[-1] > np.max(c[:-1]):
            nh_rows.append({'code': sym[2:], 'name': nm, 'ind2': ''})
    nh_rows.sort(key=lambda x: x['code'])
    if nh_rows and HAVE_WIND:
        wcode = lambda c: c + ('.SH' if c.startswith('6') else ('.BJ' if c.startswith(('4', '8')) else '.SZ'))
        q = '、'.join(wcode(x['code']) for x in nh_rows)
        p = wind_analytics(f'查询{q}的所属申万二级行业')
        if p and str(p).endswith('.csv'):
            try:
                dfi = pd.read_csv(p)
                code_c = [c for c in dfi.columns if '代码' in c][0]
                ind_c = [c for c in dfi.columns if '二级' in c][0]
                im = {str(r[code_c])[:6]: str(r[ind_c]) for _, r in dfi.iterrows()}
                for x in nh_rows: x['ind2'] = im.get(x['code'], '') or '—'
            except Exception as e:
                log('  申万行业匹配失败', e)
        else:
            log('  申万行业取数失败，行业字段留空')
    elif nh_rows:
        log('  无 Wind，历史新高个股行业字段留空')
    ad['nh_detail'] = {'date': DATE, 'count': len(nh_rows), 'rows': nh_rows}
    summary['modules']['nh_detail'] = len(nh_rows)

    # ---- ③ 两融（T+1）----
    log('③ 两融')
    b = days_ago(10)
    p = wind_analytics(f'查询{b.year}年{b.month}月{b.day}日至{DSTR}沪深市场每日融资余额融券余额')
    if p and str(p).endswith('.csv'):
        df = pd.read_csv(p)
        cols = list(df.columns)
        rz = [c for c in cols if '融资余额' in c and '融券' not in c][0]          # 注意「融券余额」是「融资融券余额」子串
        rq = [c for c in cols if '融券余额' in c and '融资融券' not in c][0]
        g = df.groupby('交易日期').agg(rz=(rz, 'sum'), rq=(rq, 'sum')).reset_index()
        scale = 1e4 if g['rz'].median() < 100 else 1                              # 万亿→亿自动倍率
        ks, ad['margin']['rzye'] = upsert(ad['margin']['dates_full'], ad['margin']['rzye'],
                                          [(r['交易日期'], round(r['rz'] * scale, 0)) for _, r in g.iterrows()])
        _, ad['margin']['rqye'] = upsert(ad['margin']['dates_full'], ad['margin']['rqye'],
                                         [(r['交易日期'], round(r['rq'], 1)) for _, r in g.iterrows()])
        ad['margin']['dates_full'] = ks; ad['margin']['dates'] = [dshort(d) for d in ks]
        summary['modules']['margin'] = {'date': ks[-1], 'rzye': ad['margin']['rzye'][-1], 'src': 'wind'}
    else:
        try:
            rows = fetch_margin_em(b.strftime('%Y-%m-%d'), DATE)
            if not rows: raise ValueError('empty')
            ks, ad['margin']['rzye'] = upsert(ad['margin']['dates_full'], ad['margin']['rzye'],
                                              [(d, v) for d, v, _ in rows])
            _, ad['margin']['rqye'] = upsert(ad['margin']['dates_full'], ad['margin']['rqye'],
                                             [(d, q) for d, _, q in rows])
            ad['margin']['dates_full'] = ks; ad['margin']['dates'] = [dshort(d) for d in ks]
            summary['modules']['margin'] = {'date': ks[-1], 'rzye': ad['margin']['rzye'][-1], 'src': 'eastmoney'}
            log('  两融走东财兜底口径（与Wind口径差约0.3%）')
        except Exception as e:
            log('  两融取数失败，保留旧值', e)

    # ---- ④ 资金流 TOP5 ----
    log('④ 资金流')
    def flow(q):
        p = wind_analytics(q)
        if p is None: return None
        df = pd.read_csv(p) if str(p).endswith('.csv') else None
        if df is None or len(df) < 1: return None
        nm_c = [c for c in df.columns if '简称' in c][0]
        v_c = [c for c in df.columns if '净流入' in c][0]
        return [{'name': re.sub(r'\(申万\)', '', str(r[nm_c])), 'v': round(float(r[v_c]), 2)}
                for _, r in df.head(5).iterrows()]
    flow_ok = True
    for key, q in [('l1_in', f'{DSTR}申万一级行业主力资金净流入前5名'),
                   ('l1_out', f'{DSTR}申万一级行业主力资金净流出前5名'),
                   ('l2_in', f'{DSTR}申万二级行业主力资金净流入前5名'),
                   ('l2_out', f'{DSTR}申万二级行业主力资金净流出前5名')]:
        r = flow(q)
        if r is not None:
            sg = -1 if 'out' in key else 1            # 大涨日「净流出前5」可能混入正值，按符号过滤
            ad['flow'][key] = [x for x in r if x['v'] * sg > 0]
        else:
            flow_ok = False
    if not flow_ok:
        try:
            em = fetch_flow_em()
            if em is None: raise ValueError('push2 不可用')
            ad['flow']['l1_in'], ad['flow']['l1_out'] = em
            ad['flow']['l2_in'], ad['flow']['l2_out'] = em[0], em[1]   # 东财无两级拆分，同源填充
            ad['flow_src'] = 'eastmoney'
            log('  资金流走东财行业兜底口径（≠申万，L1/L2 同源）')
        except Exception as e:
            log('  资金流取数失败，保留旧值', e)
    else:
        ad['flow_src'] = 'wind_sw'
    summary['modules']['flow'] = {'l1_out0': ad['flow']['l1_out'][0] if ad['flow']['l1_out'] else None}

    # ---- ⑤ 龙虎榜 ----
    log('⑤ 龙虎榜机构席位')
    try:
        lhb = lhb_inst(DATE)
        pct_of = {u['symbol'][2:]: round((float(u['trade']) / float(u['settlement']) - 1) * 100, 2)
                  for u in uni if float(u.get('settlement') or 0) > 0}          # 每个标的当日涨跌幅
        for r in lhb['buy'] + lhb['sell']:
            r['pct'] = pct_of.get(r['code'])
        ad['lhb'] = lhb
        li = ad.setdefault('lhb_inst', {'dates_full': [], 'dates': [], 'v': []})
        ks, li['v'] = upsert(li['dates_full'], li['v'], [(DATE, lhb['inst_day_net'])])
        li['dates_full'] = ks; li['dates'] = [dshort(d) for d in ks]
        summary['modules']['lhb'] = {'buy': len(lhb['buy']), 'sell': len(lhb['sell']),
                                     'inst_day_net': lhb['inst_day_net']}
    except Exception as e:
        log('  龙虎榜失败，保留旧值', e)

    # ---- ⑥ ETF（份额T+1回标；Wind 披露口径：当日标签+份额同值=未披露结转）----
    log('⑥ ETF')
    ETFS = {'510300': '沪深300ETF', '510500': '中证500ETF', '512100': '中证1000ETF',
            '588000': '科创50ETF', '159915': '创业板ETF'}
    trade_dates = [d.replace('-', '') for d in ad['indices']['上证指数']['dates_full']]
    td_set = set(trade_dates)
    def prev_td(ds):
        prevs = [t for t in trade_dates if t < ds]
        return prevs[-1] if prevs else ds
    def shr_asof_of(amt_date, shr_label):
        lbl = str(shr_label)[:10]
        return prev_td(lbl) if re.match(r'^\d{8}$', lbl) else prev_td(amt_date)
    b8 = days_ago(8)
    for code, nm in ETFS.items():
        suffix = 'SH' if code.startswith('5') else 'SZ'
        p = wind_analytics(f'查询{code}.{suffix}自{b8.year}年{b8.month}月{b8.day}日至{DSTR}每日基金份额和成交额')
        if p is None or not str(p).endswith('.csv'):
            # 公开兜底：仅当日成交额（腾讯行情），份额冻结保留旧值
            try:
                amt = fetch_etf_amt_qq(code)
                for row_ in ad['etf']['rows']:
                    if row_['code'] == code: row_['amt_today'] = amt
                log(f'  {code} 份额无 Wind 冻结，成交额走腾讯兜底 {amt} 亿')
            except Exception as e:
                log(f'  {code} 取数失败，保留旧值 ({e})')
            continue
        df = pd.read_csv(p)
        amt_c = [c for c in df.columns if '成交额' in c and '时间' not in c][0]
        shr_c = [c for c in df.columns if '份额' in c and '时间' not in c][0]
        amt_t = [c for c in df.columns if '成交额' in c and '时间' in c][0]
        shr_t = [c for c in df.columns if '份额' in c and '时间' in c][0]
        ser = ad['etf']['shr_series'][code]
        pairs = []
        prev_shr = None              # Wind 当日标签披露口径：结转陈旧值=与前一交易日同值，按「值是否变化」识别
        for _, r in df.iterrows():
            dt = str(r[amt_t])[:10].replace('-', '')
            if dt not in td_set or pd.isna(r[shr_c]): continue
            raw = float(r[shr_c])
            shr = raw / 1e8 if raw > 1e8 else (raw / 1e4 if raw > 1e4 else raw)   # 单位自动判别
            lbl8 = str(r[shr_t])[:10]
            if re.match(r'^\d{8}$', lbl8) and lbl8 == dt:
                if prev_shr is not None and abs(shr - prev_shr) < 1e-9:
                    continue                               # 当日标签+份额同值 → 未披露结转，跳过
                pairs.append((dt, round(shr, 2)))          # 当日标签+份额变化 → 真实披露，asof=当日
            else:
                pairs.append((shr_asof_of(dt, r[shr_t]), round(shr, 2)))
            prev_shr = shr
        ks, ser['v'] = upsert(ser['dates_full'], ser['v'], pairs)
        ser['dates_full'] = ks; ser['dates'] = [f"{d[4:6]}/{d[6:8]}" for d in ks]
        for row_ in ad['etf']['rows']:
            if row_['code'] == code:
                row_['shr_latest'] = ser['v'][-1]; row_['shr_asof'] = ks[-1]
                row_['shr_wow'] = round(ser['v'][-1] - ser['v'][-6], 2) if len(ser['v']) > 5 else None
                row_['shr_mom'] = round(ser['v'][-1] - ser['v'][-22], 2) if len(ser['v']) > 21 else None
                amt_row = df[df[amt_t].astype(str).str[:10] == DATE]
                if len(amt_row) and not pd.isna(amt_row.iloc[0][amt_c]):
                    row_['amt_today'] = round(float(amt_row.iloc[0][amt_c]), 2)
    summary['modules']['etf'] = {r['code']: r['amt_today'] for r in ad['etf']['rows']}

    # ---- ⑦ 宏观（仅 Gildata；无公开兜底则保留旧值）----
    log('⑦ 宏观流动性')
    if HAVE_GIL:
        b20 = days_ago(20)
        q_d = f'查询{b20.year}年{b20.month}月{b20.day}日至{DSTR}'
        dr = gildata_macro(q_d + '银行间质押式回购加权利率7天DR007', f'{WORK}/gil_dr007.csv')
        if dr is not None:
            # DR007 查询会同时返回 当期值/同比增长率/环比增长率 三种指标，只取当期值
            dr = dr[dr['name'].str.contains('当期值')].sort_values('date')
            ks, ad['macro']['dr007']['v'] = upsert(ad['macro']['dr007']['dates_full'], ad['macro']['dr007']['v'],
                                                   [(r['date'], float(r['value'])) for _, r in dr.iterrows()])
            ad['macro']['dr007']['dates_full'] = ks; ad['macro']['dr007']['dates'] = [dshort(d) for d in ks]
        y10 = gildata_macro(q_d + '中债国债到期收益率10年', f'{WORK}/gil_y10.csv')
        if y10 is not None:
            y10 = y10.sort_values('date')
            ks, ad['macro']['y10']['v'] = upsert(ad['macro']['y10']['dates_full'], ad['macro']['y10']['v'],
                                                 [(r['date'], float(r['value'])) for _, r in y10.iterrows()])
            ad['macro']['y10']['dates_full'] = ks; ad['macro']['y10']['dates'] = [dshort(d) for d in ks]
        omo = gildata_macro(f'查询{Y}年{M}月央行公开市场逆回购每日操作投放量和到期量', f'{WORK}/gil_omo.csv')
        if omo is not None:
            inj = omo[omo['name'].str.contains('投放量')].sort_values('date')
            mat = omo[omo['name'].str.contains('到期量')].sort_values('date')
            mm = inj[['date', 'value']].merge(mat[['date', 'value']], on='date', how='outer',
                                              suffixes=('_i', '_m')).fillna(0)
            mm = mm[mm['date'] <= DATE]                              # 到期量含未来排期，投放为0会污染序列
            ks, ad['macro']['omo']['inject'] = upsert(ad['macro']['omo']['dates_full'], ad['macro']['omo']['inject'],
                                                      [(r['date'], float(r['value_i'])) for _, r in mm.iterrows()])
            _, ad['macro']['omo']['mature'] = upsert(ad['macro']['omo']['dates_full'], ad['macro']['omo']['mature'],
                                                     [(r['date'], float(r['value_m'])) for _, r in mm.iterrows()])
            ad['macro']['omo']['dates_full'] = ks; ad['macro']['omo']['dates'] = [dshort(d) for d in ks]
        summary['modules']['macro'] = {'dr007': ad['macro']['dr007']['v'][-1], 'y10': ad['macro']['y10']['v'][-1]}
    else:
        log('  无 Gildata，宏观模块保留旧值（趋势图冻结；若环境有 akshare 可自行扩展）')
        summary['modules']['macro'] = 'skipped'

    # ---- 落盘 ----
    ad['date'] = DATE
    ad['generated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M')
    json.dump(ad, open(APP_DATA, 'w'), ensure_ascii=False)
    open(DATA_JS, 'w').write('window.REVIEW_DATA = ' + json.dumps(ad, ensure_ascii=False) + ';')
    json.dump(summary, open(f'{WORK}/summary_{DT}.json', 'w'), ensure_ascii=False, indent=1)
    log('DONE')
    print(json.dumps(summary, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
