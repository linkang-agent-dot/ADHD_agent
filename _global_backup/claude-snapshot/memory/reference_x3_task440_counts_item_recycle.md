---
name: reference_x3_task440_counts_item_recycle
description: X3 任务 440 ItemUsedTypeTotalCount 会把活动结束 ItemRecycle 当消耗计分（只排除了钓鱼 10072106）；消耗积分榜和回收活动共用 TimeCycle 时，线上会白送榜分
metadata:
  node_type: memory
  type: reference
  originSessionId: 6bde41d0-a0db-4b73-a00e-c72d787ba8c7
  modified: 2026-11-18T09:48:22.937Z
---

`server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs` `TriggerUsedItem`：只跳过 GM reason、凭证换银元和 `回收|10072106`（钓鱼，11-10 修）。其它活动结束时的 `item_op_activity_close_item_recycle|<cfgId>` 都照常投递 440。
- 11-18 实证：本地 3080 号 32693，挖孔 108502 结束回收 1901 铲，跨服积分榜 106031（1 铲 = 1 分）积分从 0 跳到 1901；用户看到的「2281」= 1901（回收）+ 380（真实挖格）。
- 风险：106031 和 108502 共用 TimeCycle 101109，同刻结束、先后顺序不定，线上剩余铲可能在最后一刻冲进榜（前 20 奖品是提亚马特永久皮肤）。已修（11-18）：按 reason 前缀「回收|」统一排除，由 `TriggerMeta.IsActivityCloseRecycleReason` 判断；df !5848 / dev !5849，加了结构测试 ItemUsedTaskSkipsActivityRecycleStructureTest。只改服务端 Hotfix，热更即可。选统一排除的理由：被回收且挂 440 的道具不止打捞铲，还有 3791001、1501、1214、9201001。
- 查「积分/进度对不上」时：在 Game 日志里 grep `UpdateActivityProgressScoreNtf` 找跳变点，再对 `UseRes <道具> … <reason>`。
关联 [[x3_score_activity]]
