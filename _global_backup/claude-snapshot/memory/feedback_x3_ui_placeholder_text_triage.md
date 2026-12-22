---
name: feedback-x3-ui-placeholder-text-triage
description: X3 活动界面露出 prefab 中文占位文本（「活动标题几个字」「活动描述一段字」/旧皮肤描述）的判法：先对截图时刻的资源号和会话，再查 OnShown 早返
metadata:
  node_type: memory
  type: feedback
  originSessionId: b962634c-d01d-4417-883c-49446599cc3a
  modified: 2026-11-02T08:13:31.533Z
---

2026-11-02 玩家 2623769 截图「Why is this screen in Chinese」= 万圣巡航大富翁界面标题/描述是 prefab 默认值。

判法（按顺序，别一上来就判 DLC 回退或网络）：
1. `KB\方法论\tools\x3_aics_uid_tickets.py <uid>` 找 PLAYER PIC 时间 → `ods_pb_client_application_log` 看那一刻 res_version（=安装包号才是 DLC 回退）和最近一次 ClientBoot_OnLoginAck/AutoReconnect。
2. 都正常 ⇒ 查该界面 `OnShown` 有没有在 `UIHelper.SetActivityBaseInfo` **之前**因数据为空 return（UIActvVoyage.cs:82 `voyageData == null` 就是）；以及 SetActivityBaseInfo 自己 `CActvOnline.I(cfgID)==null` 早返。
3. 再看活动开始时间是否落在玩家这次会话中间：`OnSeaAreaActivityStart`（server ActivityMeta.cs:2083）→ trigger.OnActivityStart 建数据但**不推客户端** ⇒ 在线跨开期的玩家不重登就是空数据（本案 102814 08:00 开期，玩家 07:50 起同一会话，09:16 截图）。推断未在本地服复现。

**Why:** 本案 DLC=3942 最新、断线重连都在之前，用户先猜的两个方向都不是；真因是开期不推送 + 界面早返露占位。
**How to apply:** 修法两层：服务端开期后补推；客户端数据空时也先设标题描述、prefab 占位文本清空。见 `KB\方法论\X3线上BUG修复自动化流程.md` [[reference_x3_datain_asset_query]]。

## ✅ 2026-11-16 已修（X3NEW-4035，黑五巡航 102815 开期又踩：跑马灯「活几个字」/「距束：{0}」/大奖图白块/出航点不动）
- 修复 MR：df !5631（4ed14d639e1）/ master !5632（18dea8e47ae）。服务端 `ActivityVoyageCondition.RefreshActivities` 新建 voyageData 时调用 `Master.UpdateClientActivityData`，走 Hotfix（该文件在 client 目录下，但经 `server/MakeLink.py:19` 编进 GameServer.Hotfix）；客户端 `UIActvVoyage` 空数据时先设标题和倒计时，再监听 `OnRefreshActivityData` 重刷，走 DLC。
- ☠ 11-02 只写了 memory、没修代码，结果下一节日原样复发。**查到根因就要当场开修复单或 MR**，光记 memory 不算闭环。
- 同单另一个根因：集卡册 `UICardPackFestival.cs` 原型期写死的中文常量（`// TODO[i18n]`）一直没换就上线了。**封包前要 grep 节日 UI 的 `TODO[i18n]` 和赋给 `.text` 的中文字符串字面量**。英文端缺字（「取藏品」少了「获」）= 字体没有中文字形，说明这段是写死的中文，不是 key 漏翻。
- 本机在 WT 里编服务端：`MakeLink.py` 建符号链接报 WinError 1314（没有权限），改用 PowerShell `New-Item -ItemType Junction` 建那 8 条链；`dotnet build` 别加 `--artifacts-path`，否则 RoslynAnalyzer.dll 的相对路径找不到。
