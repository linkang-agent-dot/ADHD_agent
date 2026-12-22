---
name: reference_x3_actv_group_schedule
description: X3 ActvGroupSchedule子活动派生时机/关行影响/BaseActvID互斥/航海共用储蓄罐等11-30核实的事实
metadata:
  type: reference
---
11-30 尼罗前期服修复时对 origin/dev_festival 代码核实：
- **子活动只在主活动新建那一刻派生一次**：`ServerActivityBasicMeta.OnPostInit(isNew)`→`CreateGroupActivityIds`。主活动由 TimeCycle 到点才建（`ActivityMgr.InitSingleServerActivities` 只建 IsOpen 的），不提前建。
  ⇒ 把 ActvGroupSchedule 某行 IsOn 改成 0 = 只影响**以后才开**的主活动；已开出的子活动实例落库保留，重载、重启都不删（重启只删「未开始且非已开始锚点子活动」），已付费玩家照常领奖。补建用 GM `GMRefreshGroupActivityIds`。
- **BaseActvID 互斥**（`ActivityMgr.CreateNewServerActivity` / `IsServerActivityBaseActvMutexBlocked`）：同 BaseActvID、窗口重叠的另一个实例已存在 ⇒ 新的建不出来。航海 T28 全系 102808/102810/102818… 都是 BaseActvID=102803，所以 iGame 再开 102808 不会和服龄版 102810 双开（后到的被拦下）。
- **航海储蓄罐 280002/280004/280005 被 14 期航海共用**（ActvVoyage 2803~2818 全指向）；改它们的 Pack 字段 = 所有航海期一起生效。航海成就礼包 28xxxxx 与储蓄罐的 GuildGift 历来全空（11-30 只给 2808 成就包+储蓄罐补了）。
- 既有疑点：100594 尼罗之辉累充 ForbidRestartOpen 列填的是礼包号串（210602|…），疑似串列，未修。
相关：[[reference_x3_achievepack_activity_binding]] [[reference_x3_timecycle]] [[reference_x3_recharge_isolation]]
