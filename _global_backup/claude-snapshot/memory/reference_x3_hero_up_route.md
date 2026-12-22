---
name: x3-hero-up-route
description: X3 晋升之路(武道挑战)=ActvHeroUpRoute/ActvType 44 的配置链、皮肤礼包卖点、做成节日版的可行路径与先例
metadata:
  type: reference
---

- 「晋升之路」= **ActvHeroUpRoute**，ActvType **44**，线上活动名「XX-武道挑战」。一期对应 `ActvHeroUpRoute__ActvHeroUpRoute` 的一行（44xx）：英雄、航道、强化组、章节组、进度奖励组、`UnlockPack`（通关 15 关解锁）+ `PackID`（皮肤礼包，如 4413→19183 … 4420→19218）、`ActvBg`/`RouteBg`/`OpenDialogueID`/`GiftDesc` 都按期配。
- 卖点（2026-09 数据）：8 期皮肤礼包 $39.99，渗透率 14.8%~25%（占窗口付费玩家），高于同期 $49.99 月影本体 6.4% 和 $99.99 赛米拉 1.3%。
- **能做节日版（纯配置）**：先例 `104404 信仰之路·维奥莱特` 挂在 ActvGroup 127「审判之光」里上过线（type 44 能当组内页签）。做法 = 新开一行 44xx 内容（换节日背景图）+ 一行 AO，`GroupId` 填节日组。
- ⚠️ 常驻按「开服第 N 天 + 老服圈服 W/A-B-C 分组」滚动排期（dev 已排到 10 月尼西斯 104450/104451）⇒ 节日版要避开同英雄/同服撞期，还要评估会不会分流节日里的其他皮肤礼包。
- ☠ 本机 dev_festival 工作区落后 origin（看不到 4423-4425 的 AO 行）⇒ 查这个活动一律用 `git show origin/<分支>:...`（[[reference_x3_gdconfig_truth]]）。
