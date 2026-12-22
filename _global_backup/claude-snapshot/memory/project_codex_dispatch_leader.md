---
name: project_codex_dispatch_leader
description: 用户指定某个 Claude 窗口当 Codex 各窗口的任务派送 leader，负责下指令、收反馈；本文件记录做法和各窗口状态
metadata:
  node_type: memory
  type: project
  originSessionId: 61958801-6c0f-48e6-bf3d-befc7df0a8db
  modified: 2026-11-11T11:00:27.584Z
---

2026-10-30 起，用户指定一个 Claude 窗口当 **Codex 专属任务派送 leader**：给各 Codex 窗口下指令，接收它们的执行结果和用户的反馈。

**How to apply:**
- 看进度用 `python KB\方法论\tools\codex_windows_status.py --hours 6`（列出 UUID、是否在跑、首条/最近一条用户消息、AI 最近一句）。要细看某个窗口用 `codex_session_tail.py <UUID前缀> <N>`；复盘效率用 `codex_session_timeline.py` 和 `codex_session_callstats.py`，四个工具都在 `KB\方法论\tools\`。
- **派送台 = `C:\ADHD_agent\CodexDispatch\`**（README 就是指挥手册，里面写了 Claude 经验整理出的 8 条纪律和指令模板）。下指令：`dispatch.py send <UUID前缀> <md>`，底层走官方 `codex queue --thread`，**不用用户动手**。窗口空闲就立刻开跑，正在跑就排到当前轮之后。10-30 13:54 实测主窗口 3/3 送达。没加载的 spawned 子代理会拒收（-32600）。送失败的用 `flush` 重试，收回报用 `dispatch.py reports --since 2h`。指令草稿放在 `CodexDispatch\drafts\`。
- 长期规则写进 `CodexMemory\errata\LESSONS.md`，会自动召回，已验证生效（10-30 集卡册窗口出现了 CODEX_RECALL 命中）。
- 写反馈前，先实查外部状态（MR、push、分支），不要照抄窗口自己的说法。见 [[reference_codex_session_review]]。
- ☠换 leader 时：窗口回报是按旧 leader 的会话名发的，旧窗口一走就收不到；新 leader 先 ListAgents 看在世窗口，再用 SendMessage 群发「回报改发给 <新名>」。现在的窗口多是 Claude 会话，dispatch.py reports / codex_windows_status.py 查不到它们，会返回空（11-18 6d 接 a6 时踩到）。
- 每个产物只能有一个窗口在写。发现多个 fork 窗口在做同一件事，先报给用户。

**历史快照（10-30 ~ 11-30 晚接班前）已原样归档**：`C:\ADHD_agent\KB\_自动流水\leader通知\leader快照归档_20261201前.md`（2026-12-01 memory 清理）。本文件只留规则段 + 最新一份快照；☠以后交接时**替换**上一份快照，不再往下追加。

## 12-08 14:3x 接班（leader=Claude system32-80；跟进第2/3/4包）
- 封包节点：第2包 12-09（异族一期12-17、挖孔海妖/星辉礼堡(战车抽奖)/礼物工坊(掉落合成)/阶梯12-16）· 第3包 12-16（打飞艇、圣诞寻宝、英雄换装、S1系列卡12-23、大富翁P3 12-24）· 第4包 12-23（异族二期12-31、W4贬值转盘）。
- 实查（df@12-08 14:00）：挖孔海妖7 MR已合df未进dev；zhangli在df直推礼物工坊/星辉礼堡/主城特效/企鹅玩具舰；异族!6206 Draft+cannot_be_merged+AI报Retry持锁问题，agy管线在跑R4；S1系列卡在 local/df-20261118 未提交，agy管线在跑R5；打飞艇/圣诞寻宝/贬值转盘/猜酒杯 df零提交。
- 我名下MR：!6826 dev / !6825 master 转盘$29.99 待Maintainer；!6829 dev Draft；!6802 df Draft 冲突+AI报WP-01；!6722 df 冲突；!6610 df AI OK可合。
- 在世Claude窗口仅 system32-48（busy，用途未知）。已挂AI审查Monitor。
