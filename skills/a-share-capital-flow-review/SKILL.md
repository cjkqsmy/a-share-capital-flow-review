---
name: a-share-capital-flow-review
description: 中国A股资金面复盘工作流（可移植版）。当用户要求生成A股每日复盘、资金面复盘、盘后分析、收评，或提到"复盘""每日复盘""盘后""A股复盘""资金面复盘""生成复盘网页"时触发。本技能自带完整数据管线、网页模板与种子数据，复制到任意环境后可直接运行，数据源具备多级降级能力（Wind/Gildata 缺失时自动切换到公开免费接口），最终交付一个自包含的 HTML 复盘网页。Use this skill for China A-share daily capital-flow review webpage generation.
---

# A股资金面复盘工作流（可移植版 v3.1）

生成一份「A股资金面复盘」网页：指数量能、涨跌停宽度、连板天梯、两融、主力资金流、龙虎榜机构席位、宽基ETF、宏观流动性、次日展望，共 8 个模块。

## 快速开始（3 步）

```bash
# 第 1 步：抓数据（约 2-3 分钟；把日期换成目标交易日）
python3 review_pipeline.py 2026-08-18

# 第 2 步：验证连板天梯（严格K线口径，约 1-2 分钟）
python3 lianban_verify.py 2026-08-18

# 第 3 步：撰写文案。复制 write_copy_template.py 为 write_0818.py，
# 填入当日文案后运行：
python3 write_0818.py
```

完成后 `app/index.html` 即为成品网页（双击可开，echarts 已本地化，无需联网、无需构建）。若在 Kimi 等支持网页预览的环境，用网页版本管理工具保存版本即可在线预览。

**每日只需重复这 3 步。** 管线只做数据，文案（标题/导读/天梯表/次日展望）由 AI 在分析数据后撰写——这是本工作流的核心分工。

## 目录结构

```
├── SKILL.md                本手册
├── review_pipeline.py      数据管线（①~⑦模块全自动，⑧展望不覆盖）
├── lianban_verify.py       连板天梯严格口径验证器
├── write_copy_template.py  文案脚手架（复制后改写，含全部字段说明）
├── app_data.seed.json      种子数据（含 ~4 个月历史序列，首跑自动复制为 app_data.json）
└── app/                    网页模板
    ├── index.html          页面结构
    ├── render.js           渲染逻辑（带模块守卫：数据缺失时整节隐藏不报错）
    ├── echarts.min.js      本地图表库
    └── data.js             管线生成的数据（首次运行后产生）
```

## 数据源适配层（可移植性的关键）

管线启动时自动探测环境，逐级降级。设置 `REVIEW_NO_VENDOR=1` 可强制纯公开接口模式（用于测试）。

| 模块 | 首选（需厂商接入） | 公开兜底（任何环境可用） | 口径差异 |
|---|---|---|---|
| ① 指数收盘/成交额 | Wind | 腾讯快照 `qt.gtimg.cn`（批量，收盘+成交额）→ 新浪指数K线（仅收盘） | 腾讯与交易所口径一致；新浪无成交额 |
| ① 两市成交额 | Wind 上证+深证 | 腾讯快照同源 → 新浪全A个股成交额合计 | 全A合计约 +0.6% |
| ② 宽度/涨跌停/新高 | 同花顺K线 + 新浪快照补当日 | 同左（本来就是公开接口） | 无 |
| ②b 历史新高个股行业 | Wind 批量查申万二级 | 无（留空，页面显示"—"） | — |
| ③ 两融余额 | Wind | 东方财富 `RPTA_RZRQ_LSHJ` | 约 0.3%，T+1 |
| ④ 主力资金流 | Wind 申万行业 | 东财 push2（部分网络被 IP 封禁，失败则保留旧值） | 不可比时保留旧值 |
| ⑤ 龙虎榜 | 东财 datacenter-web | 同左（本来就是公开接口） | 无 |
| ⑥ ETF 成交额/份额 | Wind | 成交额：腾讯快照 f[37]；份额：无公开源，冻结+标注 | 份额 T+1 |
| ⑦ 宏观（OMO/DR007/10Y） | Gildata | 无（保留旧值，趋势图冻结；有 akshare 可自行扩展） | — |

降级原则：**宁可保留旧值并标注，也不造数**。所有降级在运行日志中明示，页面 as-of 标签自动反映真实数据日期。

## 每日 SOP（详细）

### 第 1 步：跑管线

```bash
python3 review_pipeline.py YYYY-MM-DD
```

- 目标日必须是交易日； redo（重跑已有日期）安全：抓取失败的字段保留旧值。
- 跑完读日志和末尾的 JSON 摘要（summary），逐项核对关键数字：指数收盘、两市成交、涨停/跌停/炸板率、新高家数、两融余额、龙虎榜机构净买入、ETF 成交。
- 若某模块走了兜底口径，文案中必须披露口径（见"口径披露规则"）。

### 第 2 步：连板四方验证

```bash
python3 lianban_verify.py YYYY-MM-DD   # 产出 /tmp/lianban_YYYYMMDD.json
```

严格连板（今日涨停且昨日也涨停，按板块涨停幅度判定）必须四方交叉验证：
1. 本脚本 K 线严格口径；
2. 新浪涨停池梯队；
3. 网易金股通梯队；
4. 同花顺涨停池**两日交集法**：`data.10jqka.com.cn/dataapi/limit_up/limit_up_pool?page=1&limit=200&filter=HS,GEM2STAR&date=YYYYMMDD`，今昨两日名单取交集（无北交所覆盖）。

再对照财联社口径（含「N天M板」，通常更大）。若严格口径 ≠ 财联社口径，**双口径披露**：天梯表用严格口径，注明财联社数值与差异原因（N天M板个股逐一列在导读，不入天梯）。

### 第 3 步：写文案

```bash
cp write_copy_template.py write_MMDD.py   # 改写后运行
```

填写 `text`（标题/核心结论/8 段导读/8 枚摘要芯片）、`ladder`（天梯表）、`outlook`（次日展望）。schema 见脚手架内注释。写作规范：

- **晋级率公式**（财联社口径）：3板及以上家数 ÷ 昨日连板家数。引用财联社数字时按其原文照引。
- **口径披露**：凡数据与主流口径（财联社/Wind）存在差异，必须在导读或表注中写明两个口径的数值与原因。先例：炸板率、连板数、全A成交合计。
- **outlook**：6 条信号，每条 3 个情景，概率为整数且合计 100，`tone` 取 up/flat/down。次日回看时在前一日展望处标注命中情况（X中Y）。
- 文案只改 `text/ladder/outlook` 三个键，管线永远不会覆盖它们。

### 第 4 步：交付网页

- 本地：直接打开 `app/index.html`。
- Kimi 环境：用网站版本管理工具（type: html，project_dir 指向 app 所在目录）保存版本，把返回的 URL 给用户。
- 其他环境：整个 `app/` 目录拷到任意静态托管即可。

## app_data.json 核心 schema

```
date, generated_at
indices{指数名:{dates_full,dates,close,pct,amt}}     amt 单位亿元
turnover{dates_full,dates,total}  + turnover_src     total=上证+深证成交额(亿)
breadth{dates_full,dates,up_limit,down_limit,broken,broken_rate,new_high,new_low,...}
margin{dates_full,dates,rzye,rqye}                   亿元，T+1
flow{l1_in,l1_out,l2_in,l2_out}  各5行{name,v(亿)}   + flow_src
lhb{buy[],sell[],billboard_total,inst_day_net}       行{code,name,net(万),ratio,window,reason,pct}
lhb_inst{dates_full,dates,v}                         机构当日净买入(亿)=Σ当日窗口(机构买-机构卖)
etf{rows[{code,name,amt_today,shr_latest,shr_wow,shr_mom,shr_asof}],shr_series,names}
nh_detail{date,count,rows[{code,name,ind2}]}         历史新高个股+申万二级行业
macro{omo{dates,inject,mature},dr007{dates,v},y10{dates,v}}
text{title,hero_sub,conclusion,strip[8],ladder_title,notes{s1..s8},foot}   ← 人工
ladder{date,max_lianban,source,ladder[{lbc,name,theme}]}                   ← 人工
outlook{date,next_trade_date,signals[6]{tag,title,watch,scenarios[3]}}     ← 人工
```

## 关键坑（血泪清单，浓缩版）

1. **涨停判定按板块幅度**：主板 10%、创业板/科创板 20%、北交所 30%、ST 5%；用 `pct >= 幅度-0.003` 且 `|收盘-最高|/收盘 < 0.002` 双条件，防"触板未封"。
2. **新浪全A接口限流**：universe 抓取需重试（6×20s），K 线并发 ≤12。
3. **同花顺 K 线**接口 `d.10jqka.com.cn/v6/line/hs_{code}/01/last1800.js` 需 Referer 头；返回前复权。
4. **ETF 份额口径断裂**（2025-07-31 起）：Wind 份额时间标签改为当日，旧"当日标签即跳过"规则会冻结序列。正确规则：当日标签+数值不变=结转（跳过）；当日标签+数值变化=真实披露。
5. **龙虎榜机构净买入**：按 (代码, 交易ID) 聚合当日窗口（正则排除"连续3个交易日"），剔除 11/12 开头的可转债席位。
6. **东财 push2/push2his 在部分机房 IP 被封**（连接重置）：资金流兜底可能不可用，属正常现象，保留旧值即可。
7. **新浪 sh000985（中证全指）K 线停在 2016 年**——指数兜底请用腾讯快照。
8. **宏观数据 T+0 但两融/ETF 份额 T+1**：页面 as-of 标签已分别处理，文案引用时注意日期差一天。
9. **redo 安全**：管线对已存在日期可重复运行，失败字段保留旧值；但文案键（text/ladder/outlook）不会被管线触碰。
10. **长命令超时**：交互式 shell 约 2 分钟超时，长任务用 `nohup ... > log 2>&1 &` 后台跑+轮询日志。

## 合规

- 所有数字必须来自管线实际抓取结果或注明出处的公开数据源，**禁止编造**。
- 引用厂商数据时标注来源与日期（如 `[Source: Wind — 指数日行情, as of 2026-08-18]`）。
- 次日展望的概率是主观情景判断，页面已固定标注"非预测"。
