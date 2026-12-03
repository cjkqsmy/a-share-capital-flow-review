# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

## What Goes Here

Things like:

- Camera names and locations
- SSH hosts and aliases
- Preferred voices for TTS
- Speaker/room names
- Device nicknames
- Anything environment-specific

## Examples

```markdown
### Cameras

- living-room → Main area, 180° wide angle
- front-door → Entrance, motion-triggered

### SSH

- home-server → 192.168.1.100, user: admin

### TTS

- Preferred voice: "Nova" (warm, slightly British)
- Default speaker: Kitchen HomePod
```

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

---

Add whatever helps you do your job. This is your cheat sheet.

## 工具备注

- **kimi_finance 接口变更**（2026-11-27 确认）：close_summary / open_summary 类型已下线，仅支持 realtime_price / realtime_tech / hk_realtime_price。A股历史收盘查询返回 EMPTY_DATA，港股仅支持当日盘中。财经任务数据获取改用 kimi_search 交叉验证，美股 realtime_price 可用（注意返回时间戳可能对应前一日收盘）。

## Runtime
Runtime: agent=main | host=VM-52-224-ubuntu | repo=/root/.openclaw/workspace | os=Linux 6.8.0-71-generic (x64) | node=v24.16.0 | model=kimi/k2d8-preview | default_model=kimi/k2d8-preview | shell=bash | channel=feishu | capabilities=none | thinking=high
Reasoning: off (hidden unless on/stream). Toggle /reasoning; /status shows Reasoning when enabled.
