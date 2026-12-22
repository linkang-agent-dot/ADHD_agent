---
name: reference_x3_achievepack_activity_binding
description: X3 成就礼包(AchievePack TriggerType=14)按活动cfgID硬绑；活动换AO号(iGame→服龄克隆)必须同步改TriggerParameter，否则入口按钮隐藏+圈数不解锁
metadata:
  type: reference
---
X3 成就礼包 `Pack__AchievePack.tsv` TriggerType=14 时 TriggerParameter[0] = 活动 cfgID，三处硬比对：
- 服务端解锁：`GiftMeta.AchievePack.cs` CheckAchievementPackUnlockByVoyageLap/DigKeys/WineCup 都要求 TriggerParamVals[0]==当前活动cfgID；大富翁按累计 laps 解锁，下一圈会补解锁所有 ≤laps 的档（登录不补）。
- 客户端入口：`UIActvVoyage.HasAchievementPackGroup()` 只在存在 TriggerParam==本活动cfgID 的组时才显示成就礼包按钮 ⇒ 改TriggerParam要发 DLC(x3.config.ab)。
- 客户端列表：`GiftMeta.API.GetFirstAchievementPackGiftByTarget(ContentID)` 取**第一个** Target 相同的实例 ⇒ 同 Target 克隆新组会被旧组实例挡住，修错绑应改原行参数而非克隆新组。
- AchievePack 的 TimeCycle 列非空时还会按 TC 独立建组（不依赖活动）。
☠案例 11-27：前期服尼罗大富翁 2740 服起由 iGame 102808 改服龄 102810，组 110 仍绑 102808 ⇒ 新排期 32 服成就礼包 0 成交；修=110 TriggerParameter→102810（df/master/dev 三支 MR），服务端热更配置+客户端 DLC。数据见 `KB\产出-数据分析\X3_前期服_尼罗与大富翁_20261127\`。
**How to apply:** 任何活动换 AO 号/克隆单服版（如钓鱼前置 10072113）都要 grep AchievePack/GroupSchedule/ChainPack 等按 cfgID 绑的子件。
