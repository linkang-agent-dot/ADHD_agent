---
name: X3 TimeCycle 配置知识
description: X3 项目里 TimeCycle 表与 ActvOnline 的绑定机制、活动不触发的常见原因
type: reference
originSessionId: f6f8a545-b15c-4f6e-a240-0fc5532e47ae
modified: 2026-09-23T06:53:07.513Z
---
## 配置表位置（2026-05-25 迁移到 Git）
- **新仓库**：`C:\x3\gdconfig\`（remote `https://git.tap4fun.com/x3/gdconfig`）
- **数据目录**：`C:\x3\gdconfig\data\`
  - `C:\x3\gdconfig\data\TimeCycle.xlsx`
  - `C:\x3\gdconfig\data\ActvOnline.xlsx` — 主活动表。openpyxl 加载会因 WPS 写的非标 table ref（`ref="6:244"`）报错，需 monkey-patch：

> ⚠️ 旧路径 `C:\X3\`（SVN 时代）和 `C:\x3dev\` 都已过期，不要再读写。
  ```python
  import openpyxl.worksheet.table as tbl_mod
  from openpyxl.descriptors.base import String
  tbl_mod.Table.ref = String(allow_none=False)
  ```

## 🔴 铁律：下线/迁移活动用 `TC=0` 保配置，别用 `IsOn=0`（IsOn=0 会清实例=丢数据）
（2026-07-23 冠军之路排期迁移事故坐实，详见 [[project-x3-wonder-schedule-mismatch]]）
- **`IsOn` 是 ActvOnline 的导表过滤列**（tsv col7=bool；生成的运行时 `client/.../CfgProtos/ActvOnline.cs` 里**没有这个字段**）→ IsOn=0 的行**不导入配置** → 运行时 `CActvOnline.I(cfgId)` **返回 null**。
- 后果：`ActivityMgr.OnLoadActivity`（ActivityMgr.cs:963-967，**服启动全量 load 实例时**）遇 `cfg==null` 就把该 ServerActivity `DeleteActivity`（日志「cfgId is off, remove activityId」）→ **跑过/在跑该活动的服一重启，实例被删、玩家进度/名次/结算奖励丢失**。purge **只在重启触发，配置热更不触发**（其它 cfg==null 处只 continue/return 不删）→ 没重启的服实例还在、可救。
- **正确姿势**：要停一个还在跑/已产生玩家数据的活动 → **`IsOn=1` 保留 + `TimeController(TC)=0`**（配置行在=实例不被清+照常结算；TC=0=无触发不再开新实例）。=船只手册迁移范式「老TC=0+新活动互斥」。
- ⚠️**TC=0 会被导表校验拦，必须同时改导表器放行（2026-07-23 实测）**：`gdconfig/Tools/table_exporter/PostProcessData.py:1804 deal_actv_online_data` 对 IsOn=1 的行强制 `TimeController≠0`，报「活动ID:X 时间控制器ID:0 不能是0」。原生豁免三口（line 1668/1802）：①`SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE`（按 ActvType，已含 MULTI_STAGE_RANK/WONDER_SCORE/WC_GUESS 等榜类）②`kvkSeasonActivityCfgId` ③`ScheduleActvIDSSet`=表 `ActvGroupSchedule.ActvIDS`（但那是"子活动随主活动开"表，塞进去会改成子活动语义，别用）。**放行粒度按需求选**：整个活动类型都允许 TC=0，才把 ActvType 加进 `SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE`（冠军之路 case：type55）；若只是同类型中的单个活动需要手动部署，则新增/使用活动 ID 级集合，只放目标 ID（拼图 101831 case：`SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS={101831}`），禁止为了一个活动放开整个类型。**导表器改动必须随 tsv 一起提交 gdconfig 并传到 qa/master**，否则只推 tsv、jolt 导表必挂。⚠️另 line 1695 `if not item.IsOn: continue`=IsOn=0 行整行不导出的铁证（跨表通用，ActvGroupSchedule 表头注释也写「IsOn 0/空=不导出」）。
- **例外**：`IsOn=0` 只适合「彻底废弃、且确认没有在途实例/玩家数据」的活动（等于顺带清库）。**例外的四条核对清单（2026-07-29 马戏庆功宴 101028 实操，照着走一遍再动手）**：①**线上从未部署**——`TC=0`（从不进时间轮）+ 备注已标【勿部署】+ `ActvGroup` 空（不在任何节日面板、批量部署不会带上）三者齐 = 没有在途实例；②**本地/测试服的实例是 GM 开的测试数据**，被清正是目的，不算数据丢失；③**引用面清干净**——全表 grep 该 AO id，逐个判「真引用 vs 撞号」（怪物表/情报表常有同数字撞号）；指向它的 `ItemObtain`(type5 跳活动) 等要确认已零引用；④**改完跑本地 ExportTable 验 exit0**，日志应出现 `Skip row [<id>, ...]` = 确认该行不导出且没触发别的表的引用校验。⑤🔴**还要查「有没有别的界面把它当数据源」**（2026-07-29 补，我当天就栽在这条上）：前四条只查了"活动自己有没有数据"，漏了**宿主界面依赖**——101028 被 IsOn=0 后实例被清，扭蛋机 101027 底部那条积分轨道跟着整条消失（`InitScoreTrack` 拿不到实例即 `SetActive(false)`）。判法=全客户端 grep 该 cfgID（`grep -rn "<cfgID>" Assets/Scripts --include=*.cs`），命中常量/旁挂读取就是被人当数据源了。这类「旁挂数据源活动」正确的隐藏姿势不是 IsOn=0，见 KB\方法论\活动程序开发\X3客户端GUI知识.md「第四种情况：旁挂数据源活动」。
- 🪤**清空 `ActvGroup` 并不能让活动"隐身"（2026-07-29 实证，别拿它当下线手段）**：101028 的 group 被清空后，本地实例反而出现在**「酒馆活动」页签**下——客户端在 group 为空时会按 `ActvType` 归到该类型的默认面板（101028 是 ActvType=7 最佳酒馆类）。所以「清 group」只能让它不进节日 hub，**只要有活动实例它就会在别处冒出来**。真要断根：没数据的用 `IsOn=0`（走上面四条核对），有数据的用 `TC=0` + 不部署。凡「迁移开启时机 / 换排期 / 临时停」都用 TC=0。
- 迁移开启时机时**两件事一起查**：①本铁律（下线姿势 IsOn vs TC）②服龄带交集双开（老关前已开过的服 + 新窗口覆盖同批 → 双开，见 [[project-x3-wonder-schedule-mismatch]]）。

## 活动→TimeCycle 绑定机制
活动的时间调度**不看**子活动表（ActvLuckyWheel / ActvExchange 等）或 TimeCycle 编号是否等于 ContentID，而是看：

**`ActvOnline.xlsx` 的 H 列 `TimeController`**（第 8 列）

所以新增 TimeCycle 行后，必须同步改 ActvOnline.TimeController 让活动指过去，否则 TimeCycle 是孤儿行。

## TimeCycle 表结构（`C:\x3\gdconfig\data\TimeCycle.xlsx`）
数据从 row 6 开始，列含义：
- A 编号 / B 备注 / C IsOn / D 数据主体
- E TriggerType：1=绝对时间 2=开服时间 3=注册时间 4=海域开放 5=触发后计时 6=开服第N周
- F TriggerTime（按 E 解释）
- G DurationType / H 持续时间
- I CycleType / J 再次开放时间点
- K 循环结束方式 / L 循环结束时间

## 已知约束（TriggerType 隐性限制，未100%验证）
不同 ActvType 对绑定的 TimeCycle.TriggerType 有限制，可能在服务器代码硬编码：
- **ActvType=50 许愿池**：历史上所有许愿池活动（105009/105011/105012）都用 TT=1（绝对时间），疑似硬编码要求。ActvOnline 的 TriggerType 列描述里也专门点名许愿池。
- ActvType=7 最佳酒馆：历史用 TT=1 或 TT=4，无 TT=2 先例
- ActvType=13 兑换：历史用 TT=1/3/4，无 TT=2 先例
- ActvType=10 大转盘：TT=2 有先例（101001/101010），可安全使用

如果想把某个活动改成 D21 开服相对时间触发，先确认该 ActvType 是否支持 TT=2，不支持的要走绝对时间（每期配新 TimeCycle 行）或找后端改代码。

## 导表报错"应该是绝对时间"
- 没有行号提示，只能靠二分或问后端
- 大概率是 ActvType 对 TimeCycle.TriggerType 的硬编码校验

## 🔴 跨服活动硬约束：必须 TT=1（绝对时间）

**校验位置**：`Tools/table_exporter/PostProcessData.py` 的 `deal_actv_online_data()` line 1633

**触发条件**：`ActvOnline.CrossServerRank=1` 的活动，其绑定的 TimeCycle 行 TriggerType 必须 = 1。

报错示例：
```
ActvOnline配置错误：必须是绝对时间 timeCycleId :718 activityIds: {'Vals': [10071801]}
```

**原因**：跨服活动需要在 CenterServer 端做所有 GameServer 的时间锚定聚合，必须用绝对时间；TT=2/3/4/5/6 都是按服各自计算的相对时间，无法跨服对齐。

**实战记录 X3NEW-735**：最佳酒馆 ActvID=10071801 改成跨服（CrossServerRank=空→1）后导表失败。TC=718 原是 TT=2 + "20d 00:00:00"（开服+D20相对），改成 TT=1 + 占位绝对时间 "2026-02-16 00:00:00" 即过校验。

**占位时间选择**（如实际上线时间未定、需 iGame 后台手动设）：
- 选**已过去的过期时间**（如 2026-02-16）：代码 `TimeCycleMgr.cs L708` `if (now >= start && now <= end)` 判断 → now > endTime → 不触发 OnTimeStartEvent，活动状态"已过期"，dev 环境无奖励/无入口
- 选**未来时间**（如 2030-01-01）：进定时队列，状态"未开始"
- 两者行为基本一致（都不发奖），二选一看团队偏好

## 🔴 改已有 TimeCycle 行 = 双开叠加（2026-07-15 永恒之岛 5578e75 实锤，决定合master方案）
- **实锤**：beta 330 上永恒之岛积分活动 101207 出现 **count=4 个完全相同的 live 实例**（start/end 全等）。成因=服务器活动实例化路径**没有去重/关旧守卫**，每次触发 open 就新建一个。触发源可以是"配置重部署/reload"（07-09 钓鱼案）或"窗口内反复跨天 day-update"（本次跳时 artifact）——同一个引擎缺陷。
- **含义**：直接改在用的 TimeCycle 行 → 部到"改配置时活动正开着"的老服，会给这些服**叠加重复实例、双份发奖**。
- **安全落法（✅ 2026-07-15 e13db23 实测通过，可合master）**：**只增不改**——回滚旧行为原值 + 新建 TimeCycle id(1211/1212) + ActvOnline 新行(101211/101212)。判据 **V3 实证**：某服有 101211 live 实例时，重部署同份配置 → 101211 实例数**保持 1**（不叠加）。`TimeCycleMgr.OnReload` 对已知 cfgID 直接 return，只对新增 cfgID 建实例、不碰在飞实例。对照旧方案(改旧行 5578e75)→count=4 双开。
  - **部署机制（本次实操）**：改配置生效 = **先热更(id1250 sync config)→再 deploy_app 重部署**（重部署恢复被热更打断的GM网关，且**不会冲掉热更同步的配置**，两者叠加=最新配置+GM可用）。🪤 **服务端 bin/配置管线比客户端导表慢十几分钟**：e13db23 15:41提交、客户端导表15:44、但服务端 15:46/15:54 部署仍 "config not found"，~15:5x 才追上——验服务端配置到没到用 `addserveractivitybycfgid <cfgId> --player`（返回 created=已加载 / "activity config not found"=没到）。

## ✅ 解码 TimeCycle.bytes + beta 跳时验活动实例（2026-07-15 实操机制，复用必读）
- **解码运行时值**（不启动 Unity）：`~/.claude/skills/x3-config-export/scripts/decode_protogen_timecycle.py <TimeCycle.bytes> <ID...>`。导表把 "26d 00:00:01"/"7 2 00:00:01" 转毫秒，回换速查：26d00:00:01=2246401000 / 5d23h59m59s=518399000 / 48h=172800000 / 21d=1814400000 / 15d=1296000000。TT=6 "第N周周M" 导表按 (N-1)*7+M 天转毫秒（`timecycle_def.py:67-91`，M 取 0~7），运行时**不重算**，直接加到「开服周 UTC 周日零点」锚上（见下条 2026-09-23 代码实证）。
- **查服务器活动实例 GM**：`printserveractivitybycfgid <cfgId>` **必须带 `--player <该服玩家>`**（不带会用 serverId 当 uid → 假报 "entity is not existed"）。返回 count + 每实例 id/start/end。
- **beta 跳时验开窗**（test-env skill `gm_execute setservertime`）：
  - 🪤 **绝对跳时不触发活动开窗**：活动靠**自然跨过日界的 day-update** 建实例。方法=设到日界前 5-10s、等 10-15s 让它自然跨过。
  - 🪤 **日界不在 UTC0，在"开服当天的时分秒"**（如开服 00:08:14 → 日界在每天 00:08:14，passDay 在此进位）。跨 UTC0 但没跨这个点 passDay 不动、day-update 不 fire。
  - 🪤 **setservertime 不能回拨**（往回设静默失败、时钟继续往前走）→ 跳过了某活动开窗点就补不回，只能找时钟还没过该点的另一台服。
  - ✅ **TT=2 与 TT=6 开窗机制其实相同**：都在**窗口内任意跨天 day-update** 建实例（→跳时易造 count 多实例）。2026-07-15 更正：之前以为"TT=6 只在周界开窗打不开"是**算错日历**——TT=6 "第N周周M" 用**日历周**，不是开服后每7天一段。例：开服 07-31(周五)，"第7周周二" → 09-08（不是 07-31+65d 线性算的 09-15；09-15 已过窗口所以 no server）。
  - 🔒 **精确口径（2026-09-23 读代码定案，`CSShared/Common/Server~/Modules/TimeCycleMgr.cs:30-40, 264-271` + `timecycle_def.py:67-91`）**：锚 = **开服日所在周的 UTC 周日 00:00**（`serverOpenDate.DayOfWeek` 周日=0，开服日往前退到周日；开服日本身是周日就取当天），开始时间 = 锚 + ((N-1)×7+M) 天 + 时分秒，M 取 0~7（0=锚周日本身、1=周一…7=下个周日）。⇒ 开服在周一~周六时等价于「周一起算、第1周=开服当周」；**开服在 UTC 周日时不等价**：第1周 = 该周日起的 7 天，"第1周周一" = 开服次日（按周一起算会错算到开服前 6 天）。前任数值策划 KB 写的「周锚是开服那周的周日」是对的。算例：07-26(日)锚 + 6×7+2 = 44 天 → 09-08 ✓。
  - 🪤 **容器重启(deploy_app)会清掉 setservertime 的偏移**，时钟回自然态。
  - `addserveractivitybycfgid <cfgId> --player` 用 TimeCycle 配置的**时长**但 **startTime=now**（立刻开），验不了"开窗相位/周几"，只验时长。
  - ✅ **TT=4 航海之路完整生命周期实证（2026-08-19，霍普金斯 102804 / TC2702）**：本地 3080 `ServerOpenDate=2026-08-19 08:33:08`，只用 `setservertime` 设到第 13 天日界前 8 秒并自然跨点，自动新建主活动 102804 + `ActvGroupSchedule` 三子活动（拼图 1018091、BP 1022091、商店 101332）；没有调用开活动 GM。实例记录的窗口会归一到自然日 `2026-08-31 00:00:00 ~ 2026-09-04 23:59:59`，但实际创建仍等服日界 08:33:08 的 day-update。自然跨过 `23:59:59` 后主子四项同时从玩家 ActivityMeta 清空。上次 GM 直开的旧实例若已在自然窗口前结束，不会阻止生命周期创建新实例。测试收尾用 `GMClearServerTimeOffset` 只清**持久化偏移**，当前进程仍保持跳后时间，下一次重启才恢复真实时间。

## 沉淀关联
- [[reference_x3_score_activity]] — X3 积分活动配置 + 跨服活动改造
- [[reference_x3_project_repo]] — X3 server 代码仓查询方式
- [[reference_x3_kadmin_deploy]] — 热更打断GM网关坑 + printserveractivity/setservertime GM 用法

## ★两个活动「绑定开」三种机制速查（2026-07-27 推币机+拼图双实证，按优先级选）
1. **🥇ActvGroupSchedule 主子活动绑定表（`tsv/ActvOnline__ActvGroupSchedule.tsv`）——通用真绑定，首选**：一行=MainActvID(主AO)+ActvID(子AO)+StartTime(相对主开启的偏移秒)+DurationType(2=终点跟主活动同窗/1=固定DurationTime)。服务端 `ServerActivityBasicMeta.CreateGroupActivityIds`：主活动实例创建时自动拉起子活动，**继承主活动圈服+ArkActivityId**，iGame 只需部署主活动。**通用不挑 ActvType**（在用：航海之路带美人鱼拼图/记录册/金海浮市、入侵、风暴、30留转盘、修女、马戏巡游102803→拼图101829=行10006、寻宝103101→门票阶梯103102=行10007）。⚠️~~主活动 IsGlobal（跨服全局）不触发~~ **已更正(2026-09-08)：IsGlobal 只是 GameServer 侧 return，跨服宿主改由 `CrossServerActivityBasicMeta.CreateGroupActivityIds` 按 ServerIds 下发，照样带子活动**（实证 周年庆101030弹弹乐带103905+101039），详见 [[reference_x3_actvgroupschedule_binding]]；GM 提前下掉主活动子活动不会跟着掉（子实例创建时定死终点）。
2. **双胞胎 TC**（推币机手法，适合 TC 排期的常驻活动）：推币机 106505→TC160006、夺宝通行证 106507→TC160007，两条 TC 参数逐字段相同 → 到点各自开、时间必然同步。变体=两 AO 共用同一条 TC（有先例，改窗口一处生效；代价见 [[feedback_x3_timecycle_name_legacy]]）。
3. **iGame 同窗部署**（无配置绑定时的兜底运营纪律）。
- ⚠️`ActvOnline.BaseActvID` **不是**绑定机制（服务端零逻辑消费，只作 BP 新旧版本迁移标记）；ActivityMeta 里的 `SubActivity` 是活动内任务子项，也不是这回事。
案例落地：马戏 103101 寻宝 + 103102 门票阶梯礼包走机制1（行10007），见 [[project-x3-ticket-ladder-pack]]。

## TC=0 的导表条件；节日活动统一走 iGame 部署（2026-08-25 用户定稿口径）

**业务铁律：节日活动的 `ActvOnline.TimeController` 全部填 `0`，开关与排期统一由 iGame 部署控制。**
若活动类型不在现有零 TC 白名单，必须同步补最小范围的 ID 豁免/校验适配；禁止为了过导表给节日活动挂自动 TC。
这条是节日活动专属口径，非节日活动仍按下面四类合法条件判断。

导表校验在 `Tools/table_exporter/PostProcessData.py:1828`：
```
raise Exception("ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 不能是0")
```
只有下列**任一**成立才放行：
1. `item.ActvType ∈ SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE`（`PostProcessData.py:1691`）
2. `item.ID ∈ SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS`（`:1692`；节日里不适合按整类放开的活动走最小 ID 豁免）
3. `item.ID ∈ ScheduleActvIDSSet` —— **该活动在 `ActvGroupSchedule` 里有绑定行**
4. `item.ID ∈ kvkSeasonActivityCfgId`（KVK 赛季活动）

**ActvType 豁免名单里有**（TC 可以填 0，无脑照抄没事）：
周卡 / 兑换(13) / BP(22) / BP积分 / 大富翁航海(28) / 推币机 / 转盘 / 许愿池 / 拜访 / 签到补签 /
开箱(15) / 装饰阶梯 / 登录购买 / 拓荒者之城 / BP基金 / 扭蛋(83) / 限时抢购(84) / 弹珠(86) /
英雄冠军之路 / 奇观积分 / 建造队列 / 世界杯竞猜 / 流星战 / 任务 / 多阶段榜 / KVK复活兵 / KVK跨服准备

**⚠️ 名单里没有的典型 = 拼图(ActvType 18)**。非节日独立拼图仍需真 TimeCycle 或绑定宿主；
节日拼图按业务铁律保持 TC=0，并把具体 ID 加进 `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS`。
周年庆 `101833/101834` 已于 2026-08-25 从 TC 1833/1834 改为 0，并加入 ID 豁免。
周年每日礼包 `102995/102996`（ActvType=29）也改为 TC=0：除加 ID 豁免外，`giftTrigger` 的 TimeCycle 查表必须仅在 `timeCycle != 0` 时执行，否则会在零 TC 白名单判断前提前失败。

**开工判据**：节日活动直接按 TC=0 设计，并同时检查导表豁免链；非节日活动才按类型白名单/绑定/赛季引用决定是否允许 TC=0。

### 补充：另外三条豁免路径里最阴的是 `kvkSeasonActivityCfgId`（2026-08-24 块B 实证）

上面列的四条件里，第 1 条（ActvType 白名单）最好查，第 3 条（有绑定行）也直观，
**最容易误判的是第 4 条 `kvkSeasonActivityCfgId`** —— 它取的是 **`ActvKvkSeason` 表里被引用的 ActvID**。
实例：`AO 103901「每日航迹」`（ActvType=39）能把 TC 留空，**不是因为它靠 iGame 部署**，
而是因为 `ActvKvkSeason` 有 6 行（S1-S6）指向它 → 进了赛季豁免集合。
⇒ 照它克隆一个新的 type=39 活动（如 103902），新活动**没有赛季表引用**，TC 留空就会导表报错，
   得单独走 `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS`（改 `PostProcessData.py`，那是 Jenkins 同一个构建脚本，
   合并时别丢）或建真 TC。

**通用判据**：判「这个 ActvType 能不能 TC=0」，光看类型白名单不够 ——
**还要确认你参照的那个现役样本，是不是靠另外三条路径豁免的**。
查法：① 类型在不在 `SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE`（`PostProcessData.py:1691`）
② ID 在不在 `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS`（`:1692`）
③ `ActvGroupSchedule` 有没有它的绑定行
④ `ActvKvkSeason` 有没有引用它

## ☠ 判「某活动受哪个 TC 控」只看 AO 的 TimeCycle 列，别按编号相同去认（2026-09-01 周年拼图实证）

`ActvOnline` 一行里可能出现**两个数值相同但含义完全不同**的字段：

| 格位（0-based） | 字段 | 周年拼图 101833 的值 |
|---|---|---|
| `[4]` | **ContentID**（指向该 ActvType 的内容表） | `1833` → `ActvPuzzle 1833` |
| `[7]` | **TimeCycle** | **`0`** |

周年庆拼图的 ContentID 恰好等于 TimeCycle 表里某行的行号 ⇒ **看走一格就会把一行孤儿 TimeCycle 当成活动开关**。
实际后果：一份收入审计据此报「W1-W2 拼图只剩 7 天、被砍一半」（误报）；接手核查的人第一遍也误判成
「D0 顺延 7 天、TC 没跟着挪」并提了一版改日期的 MR，回溯引用方后才发现拼图根本不读那两行。

⇒ **判据**：`git show <br>:tsv/ActvOnline__ActvOnline.tsv | awk -F'\t' '$8=="<TC行号>"'`（awk 1-based 的 $8 = TimeCycle 列）。
**扫不到引用方 = 那行 TC 是孤儿，改它等于什么都没改。**
⇒ 反向同理：活动 `TimeCycle=0` 不一定是漏配 —— 导表 `PostProcessData.py:1692`
`SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS` 白名单里的活动是**故意** TC=0、走 iGame 部署（周年拼图 101833-101836 有专门注释）。
⇒ TimeCycle 行名同样不可信（本例行名写「TC 即开关·勿提 iGame 单」，实际相反：TC=0、必须提单），
见 [[feedback_x3_timecycle_name_legacy]]、[[reference_x3_actvgroupschedule_binding]]。

## 🪤 部署活动填结束时间：整点 `00:00:00` 会被自动退 1 秒（2026-09-09 读码）
`GameServer/Modules/ActivityMgr.Ark.cs` `GMDeployServerActivity`：
```
if (endDataTime is { Hour: 0, Minute: 0, Second: 0 }) endTime -= GameTime.ONE_SEC;
```
⇒ 填 `09-18 00:00:00` 与填 `09-17 23:59:59` **等效**，不会多出那一秒的窗口。
出提单表时两种写法都对，但**同一份表里别混用**，否则核对时会以为差了一天。
另：`endTime < now` 直接拒（`ErrCodeArkIdActivityEndTimeLessNow`），会把 now/endTime 的 UTC 都打进日志，好排查。

## 🔴🔴 事故：复用「占位 TimeCycle」把别人的活动放上线了（2026-09-11）
**现象**：09-11 00:00 UTC，`100702 酒馆争霸（跨服最佳酒馆）` 在 117 个服自动开启——没人提过 iGame 单。

**根因**：`TimeCycle 1516` 是 06-03 建的**占位 TC**：
```
备注 = 活动-100702 跨服最佳酒馆-占位 (iGame 后台手动开)
StartTime = 2099-01-01 00:00:00   ← 护身符：永远到不了，所以只能后台手动开
```
08-28 配周年庆拜访装扮时（`0ab20616`）**直接改写复用了这一行**，`StartTime` 改成 `2026-09-11 00:00:00`。
而 `ActvOnline 100702.TimeController` 一直指着 1516、`IsOn=1`，于是到点自动全服开。

**为什么没被发现**：中途 `feca48ad`/`196b7530` 两次提交把 1516 的**备注清空了**，连「占位」这个线索都没了，
后来的人看到「一行没备注、StartTime=2099」很容易当成空行复用。

### ★ 铁律（配任何节日前必做）
1. **改/复用任何 TimeCycle 行之前，先反查谁的 `TimeController` 指着它**：
   `git show <ref>:tsv/ActvOnline__ActvOnline.tsv | awk -F'\t' '$8=="<tcId>"{print $1,$2}'`
   再扫 `FurnitureSkin.ShowTime`、`Pack.TimeCycleID`、`ChainPack.TimeCycle` 等所有引 TC 的列。
2. **`StartTime=2099-01-01` 是占位 TC 的标志**，不是"没配完"——它靠"永远到不了"保证活动只能后台手动开。
   见到 2099 一律当**有主**处理，宁可新建一行。
3. **新节日一律新建 TC 行，不要复用现成号**；号段顺延前也要先确认该号未被占（1504/1509/1512/1515 顺下来 →1516 正好撞上占位号）。
4. ⚠️ **配置改回去救不了已经开出来的实例**——TC 复位只防后续再开，已创建的必须 GM 删。

## ☠☠ 事故模式：TC「空备注」= 被当空闲行占用的诱因（2026-09-15 酒馆争霸误开实锤）

**事故全链**（一条 TC 行怎么从好好的变成线上误开）：
1. 2026-06-03 `94a42014` 建 `TC 1516`，备注写得很清楚：
   `活动-100702 跨服最佳酒馆-占位 (iGame 后台手动开)`，TriggerTime=`2099-01-01`(永不自动触发)，
   绑 `AO 100702 酒馆争霸(跨服+本服双榜)`。
2. **07-15~07-21 备注被合并反复冲掉**——实测在 6 个 commit 间「有→空→有→空」来回跳
   （不同分支上存着"无备注版"，每次合过来就冲一次），07-21 14:07 之后再没回来。
3. 09-01~09-07 有人看到这行 **空备注 + 2099** ⇒ 判定为空闲占位行，
   改成「26周年庆-拜访装扮W2」+ TriggerTime=`2026-09-11`。
4. ⇒ 酒馆争霸从 09-11 起**自动开启 7 天**（本该只由 iGame 手动开）。

**三条可直接复用的判据/做法**：
- ☠ **备注为空 + 被 ActvOnline 引用 = 高危行**。空备注不是"没人用"，很可能是被合并冲掉的。
  占位行的备注必须写**归属 AO 号 + 为什么是远未来时间 + 勿占用**，否则迟早被人当空行用掉。
- ☠ **判「这行归谁」只看 `ActvOnline` col8(TimeController) 反查，别信备注**——备注可能是残留
  （见 [[feedback_x3_timecycle_name_legacy]]），也可能是**被后来者覆盖的别人的备注**（本例）。
- ☠ **只修一个分支没用**：备注被冲空的机制就是分支间版本互相覆盖，
  **dev/qa/master 必须同时修**，否则下次合并又被冲回去。

**全表体检方法（已固化成工具，别现写）**：
```bash
python C:/ADHD_agent/KB/方法论/tools/x3_tc_note_wipe_audit.py --repo C:/x3/gdconfig
```
原理=取多个历史版本的备注并集当"应有值"，跟当前比，找出「曾经有备注、现在空」的行，
再与 ActvOnline 引用表交叉，把**被引用的**标红。
2026-09-15 实跑：**88 条备注被冲空，其中仍被引用的只有 2 条**——
`1516`(酒馆争霸，已修) 和 `160008`(推币机-单服版，原备注「推币机-单服版-生命周期1」，
触发 `4d`、IsOn=1 = **真在跑的排期**，比 1516 的 2099 占位更危险，已一并补回)。
其余 86 条是已下线残留（世界杯竞猜 70+ 档 / 伊莎黛儿·林若雪礼包 / 推币机BP），无引用、风险低。

## 🔍 TC 误占的**运行时后果怎么取证**（2026-09-16 补：1516 案的下游）
配置修完 ≠ 线上干净。1516 被占 → prod 真开出了一个实例，09-16 仍在跑：
`100702` 雪花 **7684060705786691617**，09-11 00:00~09-18 00:00 UTC，**119 服 / 25,198 人**（含审核服 9998）。
**判「这个实例是 TC 自动开的还是 iGame 提单开的」＝两个指纹**（别去猜、别只看 iGame 列表）：
| 指纹 | TC 自动开 | iGame 提单开 |
|---|---|---|
| 时长 | 精确等于 TC 的 `Duration`（如 `6d23h59m59s`） | 等于单据 start/end（本案新服单是 5~6 天） |
| 覆盖服数 | 跨服活动=**整个跨服区全量**（119 服） | 只有单里那几个服（新服 2 服一组） |
取证 SQL＝`ods_user_activity` 按 `activity_id` 聚合（见 [[reference_igame_gm_send]] 末段），
**一个雪花覆盖上百服＝跨服实例，Center 统一建的**。
☠ 副作用：新服**开服当天**就被拖进跨服双榜（2840 开服 09-13、2850 开服 09-16 全部 D0 入池），
且已有 iGame 新服单的服会出现**两个一样的活动入口**（2660~2730 共 8 服）。
☠ **删实例前先确认配置修复已到 prod 分支**：1516 的修复 `df1a981c` 只在 dev，master/dev_festival 仍是坏行
⇒ 在坏窗口（到 09-18）内任何重启/配置重载会**照坏配置重建**，删了也白删。修 TC 必须三分支一起。

## ☠ 补充铁律：`IsOn=0` 会被**反向依赖**拽住——先查"谁引用我"，否则导表直接 FAILURE（2026-09-17 挖孔 108501 实证）

原铁律讲的是「IsOn=0 会清实例丢数据」（正向风险）。本次撞到**另一种**风险：
**即使确认可以安全 IsOn=0（线上没部署、无玩家数据），导表照样会挂**——因为别的表反向依赖它。

**实证**：把 `ActvOnline 108501`（挖孔-异星探索）IsOn 改 0，本地 `ExportTable.py` 直接 exit=1：
```
ERROR: depend_checks: sheet_name: ActvOnline, key: 108501 beDependSheetName: {'achievepack'}
Exception: data_name: ActvOnline, depend_keys: {108501} not existed
```
根因＝`Pack__AchievePack.tsv` 的组 **121**（IsOn=1）`TriggerParameter=108501` 引用着它。
⇒ 活动行不导出，引用方就悬空 ⇒ `Utils.depend_checks()` 抛异常 ⇒ **整条配置线卡住**。
（同型先例：屏蔽 ChainPack 647 导致 `depend_keys: {647} not existed`，见 [[reference_x3_config_library]]。）

### ⚠️ 关完之后还有一劫：**上游分支合回来会把 IsOn 静默翻回 1**
功能分支多半是在 `IsOn=1` 的基线上拉出去的；它们后续合回 dev/master 时，
tsv 合并驱动按 cell 级判定，很可能把你改的 0 覆盖回 1，**不报冲突、静默发生**
（同型实证：TC 1516 的备注被合并反复冲空 6 次，最后被人当空行占用，见本文事故模式段）。
⇒ **合并完成后主动复查**，别等活动又开起来才发现（导表不会报错，因为引用关系是自洽的）：
```bash
awk -F'	' '$1=="<AO_ID>"{print "IsOn="$7}' tsv/ActvOnline__ActvOnline.tsv
awk -F'	' '$1=="<引用方ID>"{print "IsOn="$3}' tsv/Pack__AchievePack.tsv
```
（2026-09-17 关 108501 时该仓同时挂着 9 个 digkeys 功能分支，全部还要往上合 ⇒ 高危场景）

### 关掉一个活动前，除了原五条清单，**必须加这一步**
```python
# 全表全列按分隔符切开，精确匹配该 AO id（排除撞号）
for p in glob.glob('tsv/*.tsv'):
  for r in csv.reader(...):
    for c in r:
      if TARGET in [x.strip() for x in c.replace(' | ','|').split('|')]: hit()
```
命中的**每个引用方都要判**：是该跟着一起关，还是要先摘引用。
本次两个引用方都是挖孔专属（`AchievePack` 组 121/112，Target=8501、名字都带"挖孔异星探索"）
⇒ 随主活动一起 IsOn=0 是对的，不会误伤。**若引用方是共用的（如通用成就礼包组），就不能连坐，得先摘引用。**

### ⭐ 判据：**改完必须本地 `ExportTable.py` 跑到 exit0 才能提 MR**
`Skip row [<id>, ...]` 只证明该行不导出，**不证明没把别人拽崩**——真正的判据是尾部三签名
（`protoc 成功` / `generate localization bytes success` / `MD5 values generated`）+ 零 Exception。
本次就是靠这步拦下了一个会让配置线 FAILURE 的 MR。

---

## ⑤ 事故结算收口（2026-09-18 复查 AO100702 误开实例）

误开实例 `7684060705786691617` 于 **2026-09-18 07:59:59（服务器时间）自然结束**，两套 GM 撤除方案都没执行（A=只清新服镜像 / B=全删但清零成绩），最终放它到期。

**发奖后果已查实 = 真发了两次，但损失极小**：
- 2670 上两个实例的**比赛窗口完全相同**（都 09-11 08:00 起），正常工单实例 09-17 结算、误开实例 09-18 结算 ⇒ **同一段成绩结算两遍**（不是两拨人打两个榜）。
- 误开实例 176 名参与者**全部**也在正常实例的 338 人里（交集 176/176）⇒ 服层面双结算成立，影响面封顶 = 176 人。
- 玩家层面按结算邮件 `1000046`（RankID 147 独占）交叉 09-17+09-18：**全服只 1 人两天都领** = 2670 的 uid `2587536`（09-18 10:55 领到钻石 1000 + Item_11004 ×1）。09-17 全服 157 人/10 服，09-18 全服 275 人/79 服。
- ⚠️**数仓记领取不记发送** ⇒ 重复领取人数后续可能继续涨（误开实例 176 人参与，复查时仅 7 人领）。要卡只能在邮件过期前动手；1000 钻价值远低于操作成本 ⇒ 结论 **不追回**。

查证口径（唯一邮件指纹的选法 + 四道坎 + SQL 坑）已沉淀到 [[reference_x3_datain_asset_query]] 的「误开活动有没有重复发奖」段。

### 🔴 仍未闭环（下一个接手人直接从这两条开工）
1. **`dev_festival` 的 1516 还是坏的**：`StartTime=2026-09-11` + 备注 `活动-26周年庆-拜访装扮W2`，而 dev/qa/master 已恢复成 `2099-01-01` + 保护性备注。dev_festival 是节日配置主线，**往前合就会把三个已修分支再冲回去** —— 和本次事故同一个冲备注机制。
2. **TC 1518 从来没建过**：四个分支的 `FurnitureSkin` `1001013`/`2001018`/`3001014` 的 ShowTime **仍指 1516**。在已修分支上这三件 2周年典藏家具因此指向 2099 的 TC ⇒ **永久不显示**（掉入口，不断收入，因为主购买路径 AO 105607 不读 ShowTime）。

⇒ 正确补丁只有一个，且**四分支必须一起改**（否则重演冲回）：建 TimeCycle 1518 + 三个 FurnitureSkin ShowTime 改指 1518 + 恢复 dev_festival 的 1516 为 2099。改动细节见 `KB\方法论\X3配置仓_TimeCycle占位行误占与撤配连坐_20260915.md`。截至 2026-09-18 **尚未执行，等用户过改动清单**。

## 索引钩子搬来的要点（2026-09-18）
- 判受哪个 TC 控只看 AO 第 8 格。
- TC 误占的运行时残留要单独下线；判 TC 开还是 iGame 开看「时长=Duration + 覆盖全跨服区」双指纹。
- 空备注 ≠ 没人用 = 被合并冲掉的，会被当空闲行占用 → 线上误开活动；体检用 `x3_tc_note_wipe_audit.py`，三分支必须一起补。
- 误占撤配后**同窗口双结算真发了两次奖**，判据 = 比各实例 activity_start/end_time 相同，不是看两天都领奖。

## 跨服活动改 TimeCycle 自动开（2026-10-29 远航赛查实）
- 导表 `actvonline_def.py`：ActvType 在 CROSS_SERVER_ACTIVITY_TYPES（或 CrossServerRank=1）且 TimeController≠0 ⇒ 进 `CrossServerActivityTypeTimeCycleIds` ⇒ Center `CrossActivityMgr.OnTimeStartEvent` 到点建实例（重启时 InitCrossServerActivities 补建，ForbidRestartOpen≠0 则不补）。
- 服务器范围：OpenServerList 空 ⇒ arkServerIds 空 ⇒ Center `SendAllGameMsg`、游戏服 `ActivityMgr.cs:1314` 不过滤 = **全服，新服自动进**；`OpenNeedServerTime`（如 GvG 7d）只对非 iGame 实例生效（ActivityMgr.cs:1276）；`CloseServerList` 排除个别服；TimeCycle.SchemaIds 非空 = 按 schema 分批开（AC 双周 TC 7204）。
- 双周循环先例 = GvG TC 5301：TriggerType=1 绝对时间 + CycleType=1 + ReOpenTime=14d。
- ☠ 配置驱动实例不过 Center 的同 cfg 重复部署闸（只拦 iGame 路径），与 iGame 期并存时要自己保证时间不重叠。

## 跨服活动想按服龄开（11-27 钓鱼3749 调研）
- ☠跨服行(CrossServerRank=1)导表只许 TriggerType 1/7，不能挂服龄 TT=2(`PostProcessData.py:1708`)；ActvType 不在 `actvonline_def.py` SINGLE_SERVER_ACTIVITY_TYPES 的话挂 TC 会落成玩家级活动、榜不发奖(:633)。
- 做法=克隆单服版行(CrossServerRank 空+TT=2 TC)走 Center 托管单服(`ActivityConst.CenterHostedSingleActivityTypes` 加类型⇒非Hotfix要部署)，两行 BaseActvID 设同值互斥；先例 AC 109004↔109003、陨星 106801↔106802；GroupSchedule 子活动按主活动ID绑,要补行。详见 `KB\产出-数值设计\X3_11月黑五节日\钓鱼优化开发_20261105\前期触发与配置_调研_20261127.md`

## 2026-12-01 关单服 TC 触发的实操补充（前期服大富翁 102810）
- ☠ 关触发也别动 **TimeCycle.IsOn**：TC 行 IsOn=0 = 整行不导出，引用它的 AO 导表直接报「时间控制器ID:2708 未能查找到」（exit 1 实测）。用户 12-01 原话「ison 不能改的」。正确=只改 AO 的 `TimeController→0`（IsOn 保持 1）。
- 改完 TC 行变成「IsOn=1 但没人引用」：导表**不拦**（exit 0 实测；「开着没被引用」的拦截只对 FEATURE_OPEN_TYPE_IDS 预埋行）。TC 行留着即可，不必删。
- 本地验法：`!gm GMFireSingleServerTimeCycle <tc> 1` 后日志无 CreateNewServerActivity = 已关。
