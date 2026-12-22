# 玩家 2077865 万圣弹珠消耗与奖励逐笔核查

本报告关心的是：玩家是否实际被扣了弹珠却没有收到服务端结算奖，以及现有证据是否足以计算补偿。

**本轮直接查询证实：UTC 2026-10-30 00:00 至 11-01 00:00 的 10 局，共扣 59 颗庆典弹珠，到账 5820 枚槽奖币和 550 枚环奖币，另手动领取 1 个阶段奖励。10 局按实际收到的落点和环奖配置逐笔计算差额均为 0；未发现孤立扣费、漏记奖励或重复入账。物理轨迹本应得到多少仍然未知，不能据此断言卡球绝无经济影响，也无法计算一份有证据的应补清单。**

## 玩家实际流水已证实

账号：2077865，数仓及 Loki 服务器均为 2290。所有 10 局属于实例 `7701221264797728768`，活动配置 `101042`，内容配置 `8511`。查询期间 UTC 10-30 没有相关扣球或 Marble End；10 局均发生在 UTC 10-31。SQL 取北京时间区间 `[10-30 08:00,11-01 08:00)`，分区覆盖 10-30、10-31、11-01。

下表时间均为 **UTC 2026-10-31**。槽奖和环奖资产均为 `Item_1215`，扣费资产为 `Item_1214`；“局序号”只是本报告的展示编号。

|局|扣费时刻 UTC|扣球数|End/到账时刻 UTC|槽奖|环奖|按上报结果差额|
|---|---|---:|---|---:|---:|---:|
|1|00:28:16.556|1|00:28:26.224|200|0|0|
|2|00:28:55.588|10|00:29:07.452|720|0|0|
|3|00:29:18.940|10|00:29:31.762|1250|100|0|
|4|00:29:39.560|10|00:30:02.176|720|100|0|
|5|01:07:55.883|1|01:08:05.425|200|0|0|
|6|01:11:13.189|10|01:11:25.252|780|0|0|
|7|01:11:37.612|10|01:11:50.540|1180|150|0|
|8|01:13:27.159|5|01:13:37.601|520|200|0|
|9|01:13:56.181|1|01:14:05.704|200|0|0|
|10|01:14:17.812|1|01:14:21.296|50|0|0|
|合计||59||5820|550|0|

反馈重点小时 UTC 00:00～01:00 只有前 4 局：31 颗，槽奖 2890、环奖 200，余额累计 3090。最后一次 End/到账是 00:30:02.176，早于反馈提交时刻 00:32:46；反馈提交时间不能当作截图拍摄时间。第 4 局耗时 22.616 秒，上报槽位 `[4,4,4,4,0,0,6,1,0,0]` 按 `[50,70,100,200,100,70,50]` 相加是 720，实际入账也是 720。

阶段奖励单独记账：UTC 01:07:41.478，`actv_marble_task_reward` 发 `Item_1241 ×1`；同窗该道具独立查询只有这 1 条获得，没有消耗。该次不是普通落孔奖，也不能当成重登补结算。普通槽奖累计才推进任务，本案槽奖总计 5820，环奖 550 不混进槽奖进度。查询没有发现 `Item_1217` 福利球扣费、`actv_marble_cave_reward` 洞口奖或福利关 End，不能凭卡球截图另算一局福利关。

余额守恒也通过：1214 获得 59、消耗 59，观察到期末 0；1215 槽奖/环奖合计 6370，UTC 02:36:08.819 商店兑换扣 4250 后剩 2120。这里是查询窗口内最后观察余额，并非当前实时背包。

## 关联方法与完整性

- 本轮 Datain `TRINO_HF` 直接返回 33 条相关资产、10 条 BI 类型 17 的 End；另有无 LIMIT 的分组计数控制共 33 条，排除明细截断。所有资产 `repeat_count=1`。
- **End 到奖励存在精确事务关联：活动 End 与同局槽奖/环奖共享 `event_id`。** 4 个有环奖的事件各对应两条资产行，这不是重复发奖。不能按 `event_id` 单列去重资产；本轮用事件、原因、资产、变动类型、数量、余额联合核重，完全重复键为 0。
- Start 扣费与 End 事务 ID 不同；请求正文没有 roundId/requestId。扣费到 End 使用同实例、先后顺序、尚未配对的唯一扣费、数量、发射口和请求正文交叉配对。10 局均只有一个候选，未出现配对歧义，但这仍不是贯穿全链的服务端回合 ID。
- 10 条 End 的 `slots` 长度均等于该局扣球数；按槽位配置验算 10/10 相等；BI 里的 `ringRewardID` 逐条查配置后金额也相等。每笔扣费和每笔槽/环奖，都找到了同一时刻、同一数量、同一结余的 Loki `UseRes` / `AddRes`，10 条 Start 和 10 条 End 请求正文也与 BI 一致。
- ODS `time_zone_name=Asia/Shanghai`，`created_at` 转 UTC 后逐行等于 Unix `timestamps`；再与 Loki 请求、资产操作时刻对齐，误差阈值 10ms。没有把北京时间原样当作 UTC。
- Loki 明确查询 `{env="prod",type="app/v1",serverid="2290"}`；重点小时全玩家日志 568 条；10-30、10-31 的 marble/login 筛选分别 35、144 条，均小于 1000。首次未筛选的两个全天文件各 1000 条，**已截断，仅保留探索原件，不用于全量结论**。查询命令、UTC 边界、退出码、条数保存在同名 metadata。
- 观察到 4 条 Open、10 条 Start、10 条 End、1 条领取任务请求。没有 `settle unfinished marble game` 补结算日志，也没有未配对扣费或额外槽/环奖。10 局奖励发生在各自 End 时刻，不能解释为重启后才发到。服务端未观察到 Ack，**未从缺 Ack 推断 errCode=0**；实际入账结论来自资产流水与 AddRes。

## 配置、旧代码与当前修复的边界

当前只读快照固定为 master `ece52c462aeece9fca6828d80be7240aefd13fb7`（2026-11-05 06:29:15 UTC）。故障前取该 master 历史祖先 `7ad04e38c8652677248a36da0ce211efde347990`（2026-10-30 23:57:40 UTC）作源码配置对照；这是 Git 历史快照，**不是生产运行时配置哈希或该玩家设备的包版本证明**。

配置链为：`ActvOnline101042 → ContentID8511 → Consume1214 / SlotRewardGroup85011 / RingRewardGroup85012 / TaskRewardGroup85114 / CaveRewardGroup85015 / WelfareConsume1217 / WelfareSlotRewardGroup85013`。主表、槽/环/阶段/洞口奖励表、角度表和服务端 Marble 源码在两快照间完全未变；AO101042 仅新添一个空 `ExpiredItemReplace` 字段，没有业务值变化。逐行配置保存在 `configuration_chain.json`，差异在 `historical_ao_changes.json`。

**类型更正：真实 ActvType 是 86，BI 类型是 17。** 当前 `client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs:183` 声明 `TRIGGER_TYPE_MARBLE=86`；故障前和当前 AO101042 都填 86。BI 枚举位于 `client/Assets/Scripts/CSShared/Common/Server~/BI/BIUserCommonActivity.cs:43`，值为 17。历史报告及部分服务端注释里的“85”过时，不参与本轮过滤和判断。

服务端文件 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Marble.cs`（两快照相同）：

- `:101` Start；`:146` 扣球；`:177` 保存 runningGame。此时不发槽奖或环奖。
- `:216` End；`:240` 取 runningGame；`:250` 起核数量/福利标记和合法槽位；`:334` 结算，`:339` 写 BI End。此次玩家 10 笔有完整成功路径 BI 和实际资产作为运行证据。
- `:472` Settle；`:489` 起按上报 slots 汇总槽奖；`:502` 起累计碰环进度；`:565–567` 分别发槽奖、环奖、洞口奖；`:569` 清 runningGame；`:586` 调背包 AddItemList。阶段奖独立领取，`:457` 发 `actv_marble_task_reward`。
- `:55` Open；`:83` 若同一有效活动实例还有 runningGame，`:88` 用角度标定构建结果，`:94` 补结算。代码存在此机制不代表本玩家本次通过它到账；本次直接日志未见该补结算消息。

客户端 `client/Assets/Scripts/UI/Activity/UIActvMarble.cs:104–112` 打开界面发 Open；`:333–338` 球全部销毁回调中先发 End，再 Reset。`client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.Marble.cs:69–94` 拷贝落点和碰环列表发 End；`:320–346` 收 Open 回包更新状态。这些解释正常时序，不能代替流水。

故障前 `client/Assets/Scripts/UI/ActvMarble/MarbleManager.cs:202–235` 有“全部发射后连续 10 秒无球出局”看门狗；`:325–343` 把缺失落点补成 0 后调用结算；`:346–361` Reset 只清列表，未停用/销毁残球或隔离旧回调。该机制可以解释“已结算但球还停在画面”，也可能让补 0 或跨局回调影响客户端结果；**仅属代码机制说明，本轮未复现该玩家物理过程**。第 4 局若干 0 可能是真实落点，也可能是兜底，没有 fallback 标志可分辨。

当前 master 已含客户端修复：`MarbleManager.cs:278` 的代际守卫，以及 `:357` 起 Reset 先增加 generation、停用球根节点再 Destroy；与故障前快照不同。历史提交可见 `fc3f4fe3fbb6fc8daef0da8d1115d10e37a0730a`（11-02 12:00:55 +08，X3NEW-3949）和 `044e1c87292ed820d950f40a7b7f7a7453d4cbab`（11-02 13:43:54 +08，残球隔离整合）。本轮不重新执行修复或复现，不证明玩家设备已应用此热更。

## 定性、未决项与补偿

**已证实：**这 10 次扣球都找到对应成功 End 与实际发奖，按客户端已上报结果的服务端少发差额为 0；没有发奖事务重复或同一局多领证据。重点 4 局的“扣了完全没发”可以排除。

**未证实：**卡球时若无卡住/补 0/旧回调，本来应该落在哪些孔、撞几次环，是否会改变洞口解锁或福利关资格。日志及 BI 没有轨迹、未出局球的身份、fallback 标志或各球角度快照，不能从事后静图、重启恢复、总资产平账或代码机制推算该假想金额。

因此应补清单为 **无法计算（null）**，不是“已经算出所有意义上的应补为 0”。本轮不补发、不扣回、不 GM、不部署、不改源码/配置/业务库。若要继续追物理经济差额，需要原局连续录屏/客户端逐球轨迹或可定位该局的物理复现；缺这些材料时保持未证实。

## 可复现产物

- `round_reconciliation.json / .csv`：10 局消耗、上报槽位/环碰撞、配置验算、真实金额、事务 ID、逐行日志引用。
- `player_assets_48h.sql / .json`、`player_marble_activity_48h.sql / .json`：本轮原始业务查询与响应；`asset_count_control_48h.*` 为计数对照。
- `player_stage_item_1241_48h.*`：阶段奖励单独流水。`balance_reconciliation.json`、`assets_normalized.json`：逐事件余额和时区核对。
- `loki_focus.jsonl`、`loki_oct30_marble_login.jsonl`、`loki_oct31_marble_login.jsonl` 及 metadata：真实线上日志和查询参数；`loki_requests_normalized.json`、`loki_asset_operations_normalized.json` 为规范化结果。
- `permissions.json`、`games.json`、`metric_reference.json`、`*_columns.*`：权限、SQL范本和字段；首次元数据超时重试、首次 `appversion` 错列查询原件保留。正确登录重查另存 `player_login_48h_corrected.*`，不用于推断 DLC 已更新。
- `source/`、`source_manifest.json`、`extra_source_manifest.json`：固定 SHA 的只读源码/TSV及 SHA256。本轮未切分支、未改仓。
- 运行 `python -X utf8 collect_evidence.py player` 重查核心流水；`python -X utf8 reconcile.py` 从原件机械校验并重建汇总，成功 exit 0。`summary.json` 是主会话可直接复用的结论数据。

历史先例入口：`C:\ADHD_agent\KB\产出-验证报告\X3_AICS待修筛查_20261102\pinball_stuck_review\弹珠卡球_奖励与回调生命周期.md`。本轮复用了其调查和 SQL，再用新鲜线上证据独立核验；不把历史客服或 Jira 的“无损失”措辞当作物理足额证明。
