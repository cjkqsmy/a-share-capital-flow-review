#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
严格连板验证（独立于管线，第二步必跑）
用法: python3 lianban_verify.py YYYY-MM-DD
逻辑：全市场K线（同花顺 last1800 前复权）+ 新浪当日 OHLC 补行/覆盖陈旧行，
从目标日向前逐日判定「封死涨停」（涨幅≥板限-0.3% 且 收盘≈最高），连续≥2天=连板，剔ST/退。
总数必须与财联社连板股总数核对；不一致时按操作手册「连板口径分歧处置」处理。
"""
import sys, json, time
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
import importlib.util, os

DATE = sys.argv[1]
DT = DATE.replace('-', '')
TARGET = int(DT)
BASE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('rp', os.path.join(BASE, 'review_pipeline.py'))
sys.argv = ['x', DATE]                      # 满足管线模块的 argv 依赖（不会触发 main）
rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)

uni = None
for a in range(6):                          # 新浪跑完管线后可能限流，等待重试
    try:
        uni = rp.fetch_universe()
        if uni: break
    except Exception as e:
        print('universe retry', a, e); time.sleep(20)
if not uni: raise SystemExit('新浪 universe 限流，等约10分钟再跑')

names = {u['symbol']: u['name'] for u in uni}
klines = {}
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = {ex.submit(rp.fetch_kline, u['symbol']): u['symbol'] for u in uni}
    for fut in as_completed(futs):
        sym, payload = fut.result()
        if payload is not None and len(payload[0]):
            klines[sym] = payload
print('klines:', len(klines))

patched = fixed = 0
for u in uni:
    sym = u['symbol']; trade = float(u['trade']); settle = float(u['settlement'])
    rows = klines.get(sym)
    if rows is None or trade <= 0 or settle <= 0: continue
    o_, h_, l_ = float(u.get('open') or 0), float(u.get('high') or 0), float(u.get('low') or 0)
    if h_ <= 0 or l_ <= 0: o_, h_, l_ = trade, trade, trade
    if rows[0][-1] < TARGET:
        klines[sym] = (np.append(rows[0], TARGET), np.vstack([rows[1], [o_, h_, l_, trade]])); patched += 1
    elif rows[0][-1] == TARGET and abs(float(rows[1][-1][3]) - trade) / trade > 0.002:
        klines[sym] = (rows[0], np.vstack([rows[1][:-1], [o_, h_, l_, trade]])); fixed += 1
print('补当日行', patched, '覆盖陈旧当日行', fixed)

res = []
for sym, (darr, ohlc) in klines.items():
    nm = names.get(sym, '')
    if ('ST' in nm.upper()) or ('退' in nm): continue
    d = list(darr.astype(int))
    if not d or d[-1] != TARGET: continue
    c = [float(x) for x in ohlc[:, 3]]; h_ = [float(x) for x in ohlc[:, 1]]
    lim = rp.board_limit(sym)
    cnt = 0
    for i in range(len(d) - 1, 0, -1):
        pct = c[i] / c[i-1] - 1
        is_up = (pct >= lim - 0.003) and (abs(c[i] - h_[i]) / c[i] < 0.002)
        if is_up: cnt += 1
        else: break
    if cnt >= 2:
        res.append((cnt, nm, sym))
res.sort(reverse=True)
print('严格连板总数:', len(res))
for cnt, nm, sym in res: print(f'{cnt}板 {nm} {sym}')
json.dump([[c, n, s] for c, n, s in res], open(f'/tmp/lianban_{DT}.json', 'w'), ensure_ascii=False)
