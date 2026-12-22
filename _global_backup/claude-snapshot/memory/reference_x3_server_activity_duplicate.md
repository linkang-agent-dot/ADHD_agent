---
name: reference_x3_server_activity_duplicate
description: X3 服务器级活动在 dev/beta 莫名出现2条重复实例的根因(runtime创建路径缺去重)+诊断法(查Mongo ServerActivity)
metadata: 
  node_type: memory
  type: reference
  originSessionId: 46f5038a-0474-4334-8d67-e21183ec54be
---

# X3「服务器活动重复2条」根因 + 诊断法（2026-07-01 远航战备案）

## 现象
dev/beta 某**服务器级活动**（数据主体≠玩家）莫名出现「2个一模一样的活动」共存。实案：远航战备 ActvOnline `104801`(ActvType=48 日常小榜) 在 beta 220 有两条相同 ServerActivity。

## 判活动是不是"服务器活动"（3 层）
1. **配置**：TimeCycle 表「数据主体」列(第4列) — `1=玩家(个人活动) / 2=奇观 / 3=天下大势 / 4=服务器`。≠1 就是服务器/共享活动。
2. **运行时**：实例落 Mongo `gs_game_<服>.ServerActivity`（不是玩家 `ServerPlayer`），`isGlobal:true`。
3. **代码**：服务端走 `ActivityMgr` 服务器路径，不是 `ActivityMeta`(玩家个人)。

## 根因（真因 = 两条创建路径去重不一致 + beta 反复拨钟/热重载）
> **2026-07-06 更新（1910服客诉案）**：①`HandleSingleServerTimeStartEvent` 去重缺口**仍未修**（ActivityMgr.cs:503-521，line 520 无条件 CreateNewServerActivity，checkout 93f801ee6be）。②发现**第三条重复路径：iGame/ark 部署无去重**——`OnDeployArkActivityReq`（ActivityMgr.Ark.cs:192）直接 CreateNewServerActivity，`CheckCanDeployArkActivity`（同文件:212-250）只校验 JSON/cfg存在/endTime<now，**没有"同 cfgId 已在线"检查**；同 cfgId 部两次=2条实例。玩家侧按雪花 id 逐实例同步进 `Data.activityDict`（ActivityMeta.cs:1359,1495-1516）→ **2条实例=客户端出现2个一样的活动入口**（线上不拨钟也能复现，重复部署即可）。诊断仍用下面 Mongo 法，看同 cfgId 是否多条 + 各自 arkActivityId。
- **启服路径** `ActivityMgr.InitSingleServerActivities`(ActivityMgr.cs:397-421)：**有去重**——建前查 `mCid2Ids` + `ServerActivity.Equals(originSeaArea,endTime)`(ServerActivity.cs:265 单服时就是 `Data.endTime==endTime`)，已存在就跳过。
- **运行时到点路径** `OnTimeStartEvent → HandleSingleServerTimeStartEvent`(ActivityMgr.cs:503-521)：**无去重**——直接 `CreateNewServerActivity`，TimeCycle 开始事件每 fire 一次就建一条。
- `OnTimeStartEvent` 订阅 `TimeCycleMgr.OnTimeStartEvent`，**服务器游戏时钟每越过一次 TimeCycle 开始时间就 fire**。beta/本地服为测节日反复拨钟(220 钟常在未来)，时钟第二次越过绝对开始时间(或 TimeCycle 热重载重新入队)→start 事件再触发→走无去重路径→多建一条。
- 配置表头注释「其他主体类型改 timeCycle 会额外创建一个活动(2个共存)」= 同一去重缺口的**配置热重载版本**；拨钟是另一种触发。
- ⚠️**别赖到配置头上**：不间断活动 endTime 是固定常量(`GameTime.MaxTimestamp`=253402300799999=9999年)，永不变；个人活动(数据主体=1)是原地更新玩家时间不会重复。两条实例 endTime 完全相同 = 证明 endTime 没变过、不是有人改表。

## 诊断法（照做，别猜）
1. **查有几条实例(权威)**：`python scripts/mongo_query.py find --server <服> --collection ServerActivity --filter '{"cfgId": <ActvOnline六位号>}' --limit 20`（test-env-prepare-x3 skill）。字段=`cfgId/startTime/endTime/isGlobal/dailyRank`；有 `arkActivityId` 才是 iGame 部的，无=纯配置/TimeCycle 触发。
2. **确认配置没被改**：`git blame` tsv 那行 + `git log -S "<活动名>" -- data/TimeCycle.xlsx`；必要时 python+openpyxl 逐版本抽该行关键列去重(实案 76 版本 zero 变动)。
3. ⚠️**beta 服 OS 日志读不了**：林康 JumpServer 账号对 `x3-beta-qa-00N-sv-x3a3` 报「没有资产」(`p` 列全部授权也空)→抓不到 `.log` 文件；ServerActivity Mongo 就是权威运行时状态，别在日志上耗。

## 清理
GM 一条：`GMTakedownServerOrCrossActivityByCfgId <cfgId>`(ActivityMgr.GmTakedown.cs)——把该 cfgId **所有**实例都下掉+通知客户端，下次 Init 按当前配置**只建1条**(endTime一致后不再重复)。跑完复查 Mongo 剩1条。
## 根治 + 责任人
给 `HandleSingleServerTimeStartEvent` 补上和启服路径一致的去重(建前查 `mCid2Ids`+`Equals`)，堵住 runtime 重复触发。
- **作者/根**：两条路径都由 **陈宝成(chenbaocheng/cbc)** 在同一提交 `2eaa5cca`(2024-07-31, Jira **X3-5953**「大转盘·修改时间至第三次活动开启时活动无法开启」)加入——**启服 Init 路径加了去重(ActivityMgr.cs:397-421)、运行时 OnTimeStartEvent 路径漏了(503-521 直接 CreateNewServerActivity)**，去重不对称就是根，非后人改坏、非配置问题。该活动模块归 cbc(ServerActivity.Equals 有 `// TODO ... by cbc`)。要根治找他。
- 讽刺点：X3-5953 本身就是修「调时间导致活动开不了」的单，结果 runtime 路径自己留了去重缺口→调时间/热重载再触发就多建一条。

## 关联
[[reference_x3_timecycle]]（数据主体/TriggerType 枚举）· [[reference_x3_kadmin_deploy]]（Mongo/JumpServer 入口）· [[reference_x3_score_activity]]（积分/服务器活动）

## 本地/测试服的第三种"重复"：同一 cfgId 被 GM 反复开 ⇒ HUD 里冒出多个一模一样的入口（2026-08-26 3080 实证）
现象：周年巡航子 hub 底部同时出现**三个「巡航珍宝集市」页签**，看着像配置把集市配重了。
**一条命令定性**：`!gm @<uid> GMPrintServerActivityByCfgId 101348` → `count=3`（三个实例、三个不同起始时间）
⇒ 是测试环境被重复 `GMAddServerActivityByCfgId` 开出来的，**配置侧一周只有一个**，不是 BUG。
清法：`GMRemoveServerActivityByCfgId <cfgId>` **会删掉该 cfgId 的全部实例**，再重开 1 个；
代价 = 这些实例里玩家已有的兑换/进度记录一起没。验收中途别随手清。
⇒ 判「界面里同一个活动出现多次」先看 `count`，再看配置，顺序别反。


## 📐 第三种形态：**同 cfg 每服 4 个实例** = 2 套排期 × 2 个来源（2026-09-11 罗盘累充实证）

`100604`(罗盘累充W1) / `103904`(每日豪礼-罗盘) 在 prod **96 服各 4 个实例**，共 384 个/cfg。
拆开看是两个维度叠乘：

**维度一：两套排期窗口**（同一 cfg 两种时长）

| 窗口 | start → end | 时长 | 来自 |
|---|---|---|---|
| A | 09-07 08:00 → 09-14 07:59 | **7 天** | `DurationType=2` 随宿主（跟 W1 大富翁 `102806` 同窗）|
| B | 09-11 08:00 → 09-21 07:59 | **10 天** | `DurationType=1` 自带起始、固定 10 天 |

☠ **根因 = 改过绑定行的 DurationType，改前建的旧实例没清**（块 A 台账 D59 把 `10728/10734`
从 DT=1 改成 DT=2）。**改 DT 只影响之后新建的实例，已存在的旧实例会带着旧窗口一直跑**
⇒ 排期类配置改完必须查一遍存量实例，否则新旧两套并存。B 那套跨期，会跟下一期（`100621` W2）再撞一次。

**维度二：同一套排期被建了两遍**（早批/晚批），两批 start/end 完全相同、只有 id 不同。
一般是「iGame 单部署」和「GS 绑定自动带出」各建了一个。

### 🔍 怎么分批：雪花 id 的高位就是创建时间戳
早批全是 `7681282…`、晚批全是 `7681290…`，**前 7 位就能分开**。
- 有 iGame 对照表时：表里有的=iGame 单建的，表里没有的=绑定带出的
- 没有对照表时：**同服同窗口的两条取 id 大者 = 晚批**。两种判法在 `103904` 上交叉验证完全一致
  （取大者 96 条全是 `7681290`，被排除的 96 条全是 `7681282`）
- 旁证：两个 cfg 在同一服的实例 id 只差 1（`…255300` / `…255299`）⇒ 同一时刻批量创建

### 清理时的判据
按**目的**筛，不要按批次筛。要消除"跨期重叠"就筛 `end`（所有 end=下期开始之后的都得删），
按早批/晚批筛会漏掉另一批里同样跨期的那些。
（本次实战差点栽在这：口径从"删 09-21 结束的"跑偏成"删晚批"，结果单子漏了早批里同样 09-21 结束的 96×2 条。）

相关：[[reference_x3_datain_asset_query]]（数仓查雪花 id）· [[reference_igame_gm_send]]（按 id 精确删的 GM）
