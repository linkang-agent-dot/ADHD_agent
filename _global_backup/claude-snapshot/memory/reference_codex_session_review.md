---
name: reference_codex_session_review
description: 复盘 GPT/Codex 窗口效率的方法+工具，以及 10-29~30 复盘出的 Codex 通病
metadata:
  node_type: memory
  type: reference
  originSessionId: 61958801-6c0f-48e6-bf3d-befc7df0a8db
  modified: 2026-10-30T03:28:11.136Z
---

**会话位置**：`%USERPROFILE%\.codex\sessions\YYYY\MM\DD\rollout-*.jsonl`（同一起点 fork 出的窗口首几条 user 消息相同）。控制台直接 print 中文会乱码，跑脚本要设 `PYTHONIOENCODING=utf-8` 并重定向到文件。

**工具**（`KB\方法论\tools\`）：
- `codex_session_timeline.py <jsonl> [-v N]`：按用户轮次列出调用数、报错数、输出量、用户原话、AI 最后一句。
- `codex_session_callstats.py <jsonl>`：按类型统计调用次数和耗时（内联 py 桥接 / 读搜 / git / 截图 / sleep）。

**2026-10-30 复盘结论**（集卡册窗口 1436 次调用、21 小时，只改了几处布局和文案）：
1. UI 靠截图试坐标：`anchoredPosition` 出现 785 次，没先查锚点/布局组件/绑定。
2. 每次操作 Unity 都起一个新的 `python -` 桥接进程（488 次，约 43 分钟），没合并成批量调用。
3. 接手 Claude 的活不先读 KB 里的现成方法（GUI 知识、`x3_game_rec.py`/`x3_review_rec.py` 录屏），用户提醒 4 次后才去读。
4. 不自验：问题都靠用户圈出来；进度汇报虚高（只改了文档却说已进包）；经常停住，要用户催「继续」。
其他窗口（清理、竞品监控、黑五）也是同样的通病。**跟 Codex 窗口沟通**：ListAgents/SendMessage 只能看到 Claude 会话，看不到 Codex 窗口。`codex exec resume <UUID> "<prompt>"` 能续跑那条会话，但窗口还在跑时会另起进程，抢着改同一批文件，用户在窗口里也看不到这条消息。所以先看 jsonl 的 LastWriteTime：窗口在跑就给用户一段话让他自己贴；要改 Codex 的长期行为就写错题本（下面这条）。

10-30 已按用户要求写进 Codex 错题本 `C:\ADHD_agent\CodexMemory\errata\LESSONS.md`，共 4 条，标「2026-10-30 新增」：接手先读前人产物 / 交付前自验+分栏汇报 / UI 禁截图试坐标 / Unity 桥接合并调用。`AGENTS.md` 没改。
