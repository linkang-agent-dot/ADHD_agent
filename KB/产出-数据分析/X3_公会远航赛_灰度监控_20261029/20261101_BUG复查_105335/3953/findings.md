# X3NEW-3953 只读调查结论（2026-11-01）

判定：UNCONFIRMED。已证实玩家持续发送接任务请求，但未发现任务领奖请求或成功领奖记录。优先核对当前任务是否已完成待领取；没有玩家 curTask 存档，不能确诊为残留槽位 BUG，不能直接清任务。

## 已证事实

- 玩家 2599280、服 2660，本期 runtime activityId=7701995844969693184、cfg=109401。日志查询均 prod/PlayService/2660，单窗不超过 24h；精确远航赛请求查询未饱和。
- 10/30 12:55:24 发 JoinReq；13:03:50 首次个人接取请求 type=1/slot=0/questId=1/op=0；随后 13:09、13:11、22:01 重复接取个人 slot1/quest1。11/1 04:55–04:58 又尝试公会任务，最后刷新个人 slot1。只证明请求发生，不证明请求成功。
- 10/29–11/1 查询时点共 33 条该玩家远航赛请求，没有 GuildRegattaTaskRewardReq，也没有 GiveUp 操作。见 player_regatta_timeline.json 及每日 app_focused.json。
- 数仓该玩家 cfg109401 仅一条 10/29 16:10:58 activity_start，无 activity_type20；本活动全局数仓水位已到 11/1 09:59:56，该玩家所有活动水位到 11/1 08:14:54，故不是只查到 10/29 的旧水位。见 warehouse_activity.json、warehouse_watermark.json、warehouse_user_watermark.json。
- 实时 BI 同样没有该玩家本期 type20。原始数字过滤额外撞到三条其他活动的实体号，按 JSON activityCfgID 精确解析后已排除，见 parsed_bi.json。
- 1017266 / TaskOpAck / TaskRewardAck 的 11/1 04:55–04:59 精确日志查询为 0，因此没有抓到实际拒绝返回内容；现有请求日志也没有 curTask 内容。见 recent_reject.json。
- AICS 原始 16 条消息 files 全为 null。玩家本人只报告“首个个人任务后接不了新任务、一次只能一个、无其他活跃任务”。“罗盘消失”“活动/雇佣水手加载异常、附截图”首次出自客服 AI，并无玩家原话或附件支持，不纳入根因证据。原始父目录 aics_messages_6ae6570bf46a0266109ad01a.json。

## 最新源码事实

只读 GitLab master ccb609c6482d314d311a96cf5ab170a6044360a3（11/1 01:41:50+08:00），四份源码快照在 source/，校验在 source_digests.json；没有使用落后的主工作区内容充当最新版。

- server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs:183：CheckGuildRegattaCanAccept 只要 curTask!=null 即返回 ErrCodeActivityGuildRegattaHasTask（错误码 1017266）。次数不足是另一错误码。
- 同文件:270–299：任务完成只设置 completed=true、停止任务监听并同步客户端，不释放 curTask；该阶段没有 type20 BI。
- 同文件:569–666：任务领奖核对 type/slot/questId/completed，再调用公会加分；成功后才记录 type20 BI、补个人槽、清 curTask。
- 同文件:419、450、481：当前个人槽不能刷新，放弃须匹配当前槽及 questId；普通个人任务没有独立超时自动清理路径。公会任务的超时处理在 UnionActivityMeta.GuildRegatta.cs:350，不能套用于个人任务。
- client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegattaBoard.cs:285–301：仅 curTask 的 type/slot/questId 与板上槽一致才显示“进行中/已完成”；如果槽位身份不一致，UI 可显示可接，服务端仍因 curTask 非空而拒绝。这是有源码依据的候选机制，尚无该玩家状态证据。
- 同 UI 文件:496–501：已完成格的主按钮发 TaskRewardReq；请求日志尚未出现该入口。

## 修复方向与最小验证

1. 先纯读取本玩家当前 activity.guildRegattaData：curTask(type/slot/questId/cfgId/progress/completed)、personalTasks 每槽(cfgId/questId/startTime)、completedTasks/score/usedTimes，以及当前客户端同份数据。需要当前内存/DB 快照或现有只读诊断，不执行清槽、领奖、重置 GM。
2. 若 curTask 有效且 completed=true、客户端也对应同槽：仍是待领取，完成不等于领奖；应验证选中个人 slot0 后领取入口。不能当残留直接清掉，避免吞任务奖励。
3. 若 curTask 与个人槽 type/slot/questId/cfgId 不匹配：才按孤儿占位方向复现，追谁改了槽位或持久化；修复源头并加入状态一致性保护，存量玩家一次性修正遵守 PlayerDataUpgradeRegistry。不能无条件清除所有 completed 任务。
4. 若服务端匹配、客户端缺失或不匹配：核对下发与 UI 数据合并；修复镜像/显示，保留服务端合法待领奖任务。
5. 验证至少覆盖：完成未领取仍占一个任务、领奖一次释放且积分只记一次；当前个人任务禁止刷新；非当前槽刷新不影响当前槽；过期公会槽有可靠清理；重登/热更后同槽身份与 completed 状态一致。

## 范围与证据完整性

未修改代码、配置、生产状态或 Jira。仅新增此 3953 目录的查询脚本、原始证据和结论。最早宽泛 UID app 查询因无关战斗/玩家缓存数据大量饱和已中止，保留现场；这些非 focused 的 app*.json 是不完整中间材料，不用于“未发生”判断。本报告使用每日 app_focused/bi_focused 及精确解析的最终材料。
