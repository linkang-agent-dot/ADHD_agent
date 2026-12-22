---
name: project_x3_alliance_mobilization
description: "X3 联盟总动员(万圣W3·林康)策划案案子——V1=悬赏令ActvType37换皮非新开发;09-14用户定双载体(船+人·均联盟绑定)+增益+活跃度加成+$99.99单品后代码点1→5个、实际7d非5d;含增益红线与唯一入口"
metadata: 
  node_type: memory
  type: project
  originSessionId: dad631e6-2496-4061-914d-3d5e955029eb
  modified: 2026-09-24T07:20:17.579Z
---

# X3 联盟总动员 · 节日版（2026-09-14 起）

**唯一入口**：`C:\ADHD_agent\KB\产出-数值设计\X3_联盟总动员\00_交接文档.md`（09-14 交接给同事，看这一份就能开工）
⚠️**主文档权威＝`02_X3版策划案_双载体.md`(v0.4)**；同目录 HTML 仍是 v0.3 内容，**发人前必须按 md 重生成再跑 html_inline_assets.py**

工单：【万圣节】联盟总动员·节日版 · 功能+配置 · **5d** · 林康 · **W3（10-27~11-02）**。
09-04 拍板**替代节日卡册**（卡册不做）。验收原文＝联盟进度可累积 / 按档发奖 / 个人贡献与联盟奖分开结算。

## 三条最值钱的结论

1. **V1 不是新功能开发，是「X3 悬赏令 `ActvType 37` 换皮成万圣版」**。
   线上 `ActvOnline 103701 赛季通用-悬赏令`（ContentID 3701 / RankID 701）已有：
   个人板 2 槽 + **联盟公共板 10 槽** + **抢占占位 `playerId` + 限时 `endTime` + 超时回收**
   + 每日刷新上限（500 钻刷新，失败回滚）+ 权重抽取（同 TaskType 互斥去重）+ 会内个人榜
   + 联盟积分轮次奖（每满 `UnionIntegral` 一轮）+ 周期清分补发（`RewardTime=3d`）。
   **只差四样：联盟进度条 / 双门槛奖 / 兑换店 / 称号 —— 前三样配置能搞定，只有双门槛奖要改代码。**

2. **🔴 防搭便车锁 = 集体活动的头号机制**（v0.1 漏了，靠 P2 补上）。
   集体奖必须「联盟达标 **且** 个人贡献达标」双条件才能领，否则全盟拼命有人躺领。
   - P2 实现＝`UIGangSportRewardsSubView.Union.cs:60` 的 `limitVal`
   - **X3 有现成表**＝`ActvScoreGuidInternal__ActvScoreGuidInternalReward.tsv`
     （`ScoreCondition` 集体分 + `PersonalConditon` 个人门槛 + `Reward`），纯配置

3. **「任务池混入消费任务」在 X3 已是现役做法**，不是竞品借鉴。
   `ActvKVKBounty__ActvBountyTask.tsv` 里 `TaskType=901`（单笔付费）两池各 5 条，按价位分档
   权重 200/150/120/90/90、积分 150/250/350/800/1800，**占池子 13.5%**。
   文案模板现成：`购买{0}个{1}及以上价位的礼包`。

## 零代码可得的东西（配置层）

- **排行榜是配置驱动**：`Rank__RankCfg.tsv` 加一行 `RankType=8`→全服联盟榜、`=16`→会内榜、`=18`→跨服联盟榜
  （`RankConst.HandleCfgRankType()` 启动读表自动注册）。**联盟榜名次奖自动群发全体成员**（`MailMgr.Send.cs:512`）
- **兑换店**：开 `ActvType=13` 一行 + `ActvExchange`，主活动 `ActvOnline` 第 59 列 `ExchangeActvID` 指过去（线上已 29 个实例）
- **宝箱**：`Reward.DropType`(1=万分比/2=权重抽一个) + `Item.UseEffectType=EffectTypeReward/SelectBox`
- **个人称号**（可带属性 `PositionBuff`、可设有效期）：`PlayerTitle` + `EffectTypeTitle` 道具塞进奖包
- **R4/R5 才能刷新联盟任务**：权限位 **33「公会活动管理」已存在**（`UnionClassDetail.tsv`）

## 必须写代码 / 避开的坑

- 唯一代码点＝给悬赏令的联盟奖加个人积分校验（或改挂 ActvType 54 的双门槛表）
- ⛔ **分级联赛升降段进 V2**：X3 唯一实现在 GvG，`gvgStarCount` 是 `UnionBasicData` 具名字段、
  `GvGUtils` 读死 GvG 三表、结算在 `ServerGvGRoom`，**直接换皮会和 GvG 星数互相污染**。
  届时建议做成 `map<activityCfgId,starCount>`
- ⛔ **X3 无联盟等级/经验/联盟称号概念**（`UnionBasicData.limitLevel` 是入会门槛不是联盟等级）。联盟称号降级成段位名 UI 表现
- ⛔ `ActivityMeta` 只有 `OnDayUpdate` **没有 `OnWeekUpdate`** ⇒「每周可接上限」做不了，7 天活动用每日粒度规避
- ⛔ `ActvType 12` 的玩家活动积分是**联盟总分的镜像**、退会清零，个人贡献量从未持久化。
  要双积分抄 `ActivityScoreGuildInternalCondition.cs:133`（type 54）的双写法

## ⚠️ 开工第一件事 + 未验证项

**验「同 ActvType 多实例并存」**——现役 103701 与万圣实例同时在线，配置层互斥检查，**未验证**。
底座盘点为静态读码未跑构建；跨服联盟榜(catalog 18)未追 CenterServer 完整链路。

## 待拍板 6 项

P1 联盟成员数下限 M（P2=15）· P2 节点个人门槛占满勤百分比（**最关键数值**）·
P3 消费任务门槛 · P4 联盟特权礼包给不给 ·
🔴**P5 顶级外显载体——连着 09-30 美需 DDL，09-2x 前必须拍** · P6 做不做本服联盟榜（零代码可做）

相关：[[project_x3_halloween_skins]] · [[reference_x3_actvtype_enum.md]] · [[reference_x3_rank_config_chain]] · [[workflow_handover_assetization]]

## 🔴 09-14 第二轮：用户四条定向（v0.4，已改写方案）

1. **取消节日专属包装**，做常驻形态，节日只出限定皮+换配色
2. **双载体：船 + 人**（一艘船+一个人在船上开），**两者都联盟绑定**，都在本玩法内**单独解锁**
   （人物**不是**玩家自己的英雄）
3. **两个载体都带增益**（效率型：悬赏刷新次数）；**联盟活跃度达档→活跃类积分额外+20%**
4. **节日限定船+人＝$99.99 单品**，节日期间相当于必买

### ☠ 增益红线（本案最重要一条）：**付费不能乘积分，行为可以**
- 载体（付费）只给**效率型**增益（刷新次数/上限）；积分乘数**只能靠联盟活跃度挣**
- 付费能乘积分 ⇒ 榜变钱榜 ⇒ 中低R放弃 ⇒ 「集体参与」分母塌 ⇒ 攻付费率前提没了
- 活跃度加成**只加活跃类任务积分，不加消费类**（用户口径），进一步倾向广度
- 活跃度口径建议＝**完成过≥1个任务的成员占比**（人头覆盖率），不是任务总数，否则少数人狂刷顶满就不叫总动员

### ☠ $99.99 联盟绑定单品的两个坑（不解决两头落空）
- **囚徒困境**：买了是给全盟解锁，买的人自己得到啥？不给**购买者个人专属回报**(称号/头像框/船上标识)＝所有人等别人买，卖不动
- **竞争失衡**：限定载体增益若强到没买的盟无法竞争 ⇒ 中小盟躺平 ⇒ 分母又塌。增益必须**同类不同量**(普通船+2/限定船+4)，不给独有增益类型

### 🔴 工期：代码点 1→5 个，实际 7d 不是 5d
1 防搭便车双门槛 · 2 载体增益 · 3 载体解锁 · 4 活跃度统计+分档+积分乘算 · 5 $99.99 联盟维度发货
- **压缩方案(→6d)**：V1 只做两套载体(免费默认1+限定1)，代码点2+3坍缩成布尔状态+查表，**不做收集系统/选择界面**，多套载体+收集进V2
- 硬压5d 只能砍 4 活跃度加成，但那样退化成「悬赏令换张皮」。**建议要6d保它**

### X3 增益机制现状（已核实）
- 有「外显给**战斗属性**加成」先例：`HeroStickers__StickerBuff` / `FurnitureDecorateSkin` / `PlayerTitle.PositionBuff`
- ⚠️`ActvBuff__ActvBuff.tsv` 仅10行，只有 ObtainID+BuffText ＝**回归BUFF展示表，不是功能加成系统**
- **没有**「活动内功能参数加成」机制：悬赏令刷新次数上限是 `ActvBounty`+`ConstCfg` **全局固定值**
- 最省落法＝只给**刷新次数**，读取点只有1处 `playerTaskDailyRefresh < cfg.TaskGroupNum`(`ActivityBountyCondition.cs:152`)，个人/联盟两处结构对称。完成上限/槽位要动 `TaskGroupNum`(牵连任务生成+UI布局)，进V2

### 美术选型现状
- 4版风格已出(风格1_3D卡通现役风 **alt1＝首选** / 电影感只给$99.99单品 / Q版有骷髅要改 / 手绘厚涂缩小会糊)
- 3版横向赛道布局(A俯视多泳道＝盟间比 / B侧视进度条＝节点奖 / C斜俯视纵深)生成中，最终可能A当主界面+融B的节点表现
- ☠**风格探索阶段不锁角色**(喂立绘会把画风拉回现役风,四版拉不开差距)；风格定了要**重出一轮锁角色**才是能交美术的稿
- 清单＝`包装概念图\_清单.md`(含废弃标注)，对比总览＝同目录 `_预览图.png`

### ⚠️ 产物状态
- **主文档权威＝`02_X3版策划案_双载体.md`(v0.4)**；HTML 仍是 v0.3 内容，**发人前要按 md 重生成**

## 🔴 09-14 第三轮：段位 / 分组 / 交接（v0.5 口径）

### 段位＝活动内档位，**不碰 GvG**
- 我一度把段位整个推 V2（判据＝污染 gvgStarCount），**只对一半**：
  贵的是「跨期持久化 + 升降段 + 同段分组」；**「段位分层奖励」很便宜**
- 实现拆成两类：**活动期内实时**（客户端读榜名次比对 Tier 表 → 徽记展示，**零服务端代码**）
  / **结算时**（`RankRewardSlotCfg` 的名次区间**本来就是档位语义** ⇒ 基础宝箱+名次奖一张表配完，**零代码**）
- **唯一代码点＝货架按档解锁**（`ActvExchange.ShowType` 加条件值，0.5d，**可砍**）
  —— `ShowType` 机制是活的：现役 `ShowType=3`+`ShowValue`=英雄ID 用于英雄碎片兑换（实例133536~541）
- ⚠️ 档位改用**固定名次区间**不用百分位（百分位要读榜size算比例＝反而要写代码）

### 分组：P2 已代码级查透
- **纯服务端概念，客户端零参与**：proto 无 group 字段；拉榜只传 `actvID+rankCfgID`，服务端按调用者解析组；
  **5个段位共用同一对 rankCfgID**；`ErrCodeActvUnionCompetitionNotFoundGroup=112271` 证明有分组记录
- **客户端只要三个数就能画升降段 UI，不需要 groupId**：`league` / `scoreUnitNum`(组内有积分单位数) / `ownerScoreRank`(组内真实名次)
- **升降段名次＝组内名次**（`GangSportRankSubView.cs:151-173`，降段 `scoreUnitNum-realRank < DownRank`）
- ☠**P2 两个坑别抄**：①`NotFoundGroup` 客户端死代码+空飘字(`ActivityGangSportModule.cs:384-393`)静默卡检票页
  ②`GangSportRankSubView.cs:500` Top3 只判榜数组没判奖励数组会越界
- P2 分组依据(随机/蛇形/战力)**客户端查不到**，配置只有容量上下限
- ☠**P2 服务端代码拿不到**(09-23 复核)：本机无仓(`D:\UGit\P2` 空目录)；GitLab token 搜 p2/server 只见 `ligang/mcp-p2-server`(Mongo/Redis/GM 的 MCP，不是游戏服)、`zhaoling/p2`(只有 client)⇒ 要分组算法得找 P2 服务端程序要权限。**仓库地址=`https://git.tap4fun.com/p2/gs`**(用户给)，09-23 早先实测 404；**09-23 稍后已通**(API project id=1527,默认分支 bugfix)。帮派运动会代码名=`union_competition`/`uc`：跨服分组 `cross/match/internal/uc/`(mgr.go 分组核心+group_test.go)+`cross/match/internal/ctl_uc_match.go`；game 侧 `game/play/internal/ctl_actv_union_competition.go`+`activity/actvc/actv_union_competition.go`+`activity/pdata/data_union_competition.go`；协议 `game/iproto/actv.go`(UCUnionKey/UCUnionInfo/UCGroupInfo)；搜码用 GitLab blobs search 搜「运动会」最准

### X3 分组成本（已核实）
- 🟢**榜天生支持分组，零改动**：`RankUtils.GenRankUniqueFlag(rankType,id)=$"{rankType}_{id}"`，
  ID 是自由 int64 ⇒ 第二维填 groupId 即 N 份独立榜。先例＝`HERO_CLUB_PUZZLE=179`(rankID=puzzleID)、
  cat16「每联盟一份」(`UnionActivityMeta.cs:628` 给每盟生成私有雪花id)
- 🟡 算法可抄 `CrossServerActivityGvGMeta.OnHandleGvGPrepareStatus()` **:545~683**（约60行，
  按星数→战力排序每6个切一刀，**余数用滑窗补位+影子标记**，clone 结算跳过）
- 🔴 **贵的是状态管理 600~800 行**（GvG 分组结果绑死 MapServer 房间实体，我们没战场）⇒ 正式版 3~4d
- ⚠️ 榜 catalog **必须选 8** 才有「联盟榜奖自动群发全盟」(`MailMgr.Send.cs:512`)

### ✅ 已拍板：V1 ＝ 非分组内容 + 最无脑分组
- **`groupId = unionId % groupCount`（纯函数）** ⇒ 不要账本/反查/Ntf/重连补拉/生命周期，
  **只存一个 int**(groupCount)。≤1d。正式分组**交外援做 V2**
- V1 **分组与段位解耦**：不做两级分桶；段位只管奖励分层不当分桶键
  （段位活动期内会变 ⇒ 当分桶键会导致中途换组、榜乱）
- 🔑**唯一架构要求：把 groupId 收敛到一个函数 `GetGroupId(unionId)`**，
  上层榜/结算/UI 全调它，外援只替换这一个实现。不收敛＝埋一次重写
- 兜底：组内**有积分**的盟数 < GroupMin ⇒ 只发保底不发段位奖（P2 做法）

## 🔴 09-23 第四轮：改搬 P2 联赛最终版（覆盖 #10/#11）

- 用户定向：**搬完整联赛版、不要任何兼容**。产出 `07_P2联赛最终版_策划案×代码×X3需求对照_20260923.md`（已挂进 00 入口）
- **"最终稿"判定**：策划案 = `B_帮派运动会联赛_linkang`（1vt4Dhf…）`规则说明`+`联赛分层算法`+33→71 增量页签三层叠加；☠**页签数值已漂移**（升降阈值/槽位/刷新三处与线上表不一致）⇒ **数值认 P2 线上表、规则认代码、策划案只读意图**
- **P2 代码已是完整联赛版**：升=名次AND积分、降=名次AND积分上限、0分自动降、组内盟数<GroupMin 冻结；分组=按战力降序 round-robin（**无随机**、永不按历史积分）；青铜蓄水池 group0/榜1,2；**防搭便车锁是配置字段 `CActivitySpecial.Arg2`**（之前 X3 列为唯一代码点，降级）；段位历史 `UCLeagueHistory` 联盟维度按活动隔离 = 我们要的 gvgStarCount 替代形态
- **要丢的兼容 9 处**：`UCChangeDefaultLeague` 全局开关 / KvK 节点分支+降段暂停 / `GetFixCrossCommonID` / `Members` v27 迁移+fix / 两次 2021 数据修复 / `FixTasks` 补槽 / 硬编码 cfgID / 合服迁移表 / 老服手动分组
- 策划案 53 版"按帮派积分分档结算排行奖"**从未落地**（用户 09-23 确认，代码里也没有）⇒ 该页签作废；51 版 KVK1/KVK2 双 const 代码只有一条
- 新待拍：①分组跑单服 GameServer 还是跨服 Center ③段位表数值缩放 ④分组失败服务端自动入初始段位 ⑤分组+升降段工期重估≈2d（P2 版约 550 行，非 GvG 体量）
- ✅**09-23 拍板 ②：全员青铜起 OK，但青铜也要分组（P2 青铜是全服一组蓄水池特例），晋升仍只按积分**⇒ 拆掉 P2 青铜特例三点：预告期上报全部达门槛的盟 / 删 DefaultGroupID 0·榜 1,2 偏移 / 分组后新出现的盟并入本段位人数最少组（满则新开）；青铜 `group_min` 建议 1 防小服冻结升段；详见 07 文档 §5.5

- ☠**P2 防搭便车锁"单个领联盟节点"有 bug**（09-23 子代理发现、主线已核 `ctl:1045-1062,1095`）：Arg3=联盟时把**联盟榜+联盟ID**传进个人分下限校验（跨服路径拿联盟分比个人门槛；本服路径用联盟榜 cfg 查玩家 ID 恒 0）⇒ 单领时锁形同虚设或永远领不了；"一键领"(`ctl:1627-1630`)才是对的。**X3 两条路共用一个判定函数 + 验收单列专测**
- ⚠️ 08 策划案指出的三个矛盾待拍：A 任务板底座=复用 X3 ActvBounty(00/05) 还是整搬 P2 两张表(07)；B X3 联盟榜名次奖自动群发全员需加"初始盟"过滤才能做到退盟不发；C 联赛节奏/单服vs跨服/总工期均未定，09-14 的 5.5~6d 已失效
- 08 按 P2 代码给的三条倾向（待拍）：中途入盟计入个人榜 / 后入盟可领已过节点 / 主榜改组内个人榜；02 的"征召令""联盟特权礼包"因付费换积分违红线判不做

- **UI 交互稿现状**（`x3-project\AIDocs\alliance\mobilization\联盟总动员-UI交互稿.html`，src+prototype.js，09-23 14:08 版）：5 屏+5 弹窗骨架可留，但是 09-14「无脑分组/段位只做奖励分层」口径的稿 ⇒ 联赛版 **P0 全缺四块**：撕票/门票/换盟锁/结束态 · 段位徽记+段位说明+组信息+上锁 · 任务板三区（日常1/个人2/联盟17~29、本期次数非按周、同时只持1个、R4R5刷新、品质加成红标）· 双轨进度宝箱+Arg2 锁文案+一键领；活跃度条全缺；☠现稿 `rankList` 领奖台直接取 rows[0..2] = 复刻 P2 Top3 越界坑；口径残留 6 处（本周/甲级S12/年度称号/固定1~10名/任务券花钻/同时3个）。清单=10 文档

- ✅**09-23 UI 拍板**（10 文档 §零）：撕票补一界面 / 段位补介绍界面+徽章+名（**不要**组信息，降段提示现稿已做）/ **日常任务整个砍掉只剩个人+联盟**（服务端也不搬 Daily 类型）/ 参赛次数现稿已有只改「本期」/ 品质底框要 / **加成标干掉**（reward_bonus 不做）/ 消费任务不要金框 / 满级不可接=接取时 tips / 补超时态 / **奖励接受现稿新做法，不按 P2 双列宝箱重做**。未拍：同时只持1个/R4R5刷新/接取人头像/换盟锁/预告期/排名奖按段位/兑换店/称号/活跃度/买次数/载体3项/红点

- **09-23 KVK/ZVZ 调研**（09 文档，子代理产出、主线抽核 `ExcludeActvIDs` 全服务端零引用✓ / `UnionActivityData.acEloScore` 存在✓）：①X3 **无 KvK 游戏服节点**（KvK 服 900~999 只跑地图，KVK=ActvType20、ZVZ=世界入侵 101901/ActvType19 只切场景，玩家/联盟留原服 `SceneMeta.Cross.cs:24-54`）⇒ P2 KvK 三件事整段删；合服联盟文档原样搬 ID 不变（`db_merger_server.py:114-199`）②段位历史落**联盟顶层字段**（先例 `UnionActivityData.acEloScore/acBattleHists`），☠**key 禁用 activityCfgId**（每期换皮换号下期读不到）→ 段位表/ContentID 加跨期不变「联赛线 key」（=P2 CrossCommonID 的角色）③X3 **无「A 活动冻结 B」通用机制**：`ExcludeActvIDs` 表头有列无代码读；`BaseActvID` 互斥=整期不开且谁后建谁被拦；KVK/ZVZ 战斗窗口只在第 6 天约 23h ⇒ V1 默认正常跑，要保「不降段」在降段结算前加窗口重叠判断 ≈0.5d（比 P2 只看开始时间要放宽）④跨服分组样本=GvG `OnHandleGvGPrepareStatus` / AC 战场 `HandleACMatching`（原服上报→Center 收集→到点分组→广播→回拉）但都绑玩法；服务器组可用 `TimeCycle.SchemaIds`；跨服联盟榜 catalog18 Center 链路已追完（宝山龟公会榜 101216~218 是现役例），**每组一张榜现有代码不支持** ≈1d；跨服版合计 4~5d ⇒ **V1 单服起步，跨服进 V2**

- ✅**09-23 拍板：KVK/ZVZ 不做任何特殊处理**（用户："KVK 期间不换盟就不需要"）：X3 期间玩家/联盟留原服、联盟 ID 不变、活动本身已有换盟锁(InitUnion) ⇒ P2 三件 KvK 兼容全删，连「撞期冻降段」的 0.5d 也不做，V1 正常跑看数据。**与 KVK 无关但仍要做**：段位历史用跨期不变的「联赛线 key」（非 activityCfgId）

- ✅**09-23 拍板：船走 2D 贴图不走 3D 模型**（3D 不好出）⇒ 00 §六坑9 / 02 §3.6「联盟旗舰有 3D 模型可直接渲染」作废；美需按 2D 船体贴图 + 船长立绘出

- **09-23 活跃联盟盘点**（11 文档，Datain `dl_guild_info_sum`/`ods_user_order`）：DAU≈19k·119 服；7 日活跃成员≥15 的盟 **370 个**（≥10=492，全部有活动的 2702 个多是壳）；**每服平均 3.1、中位 2 个活跃盟，91% 的服凑不出 6 盟一组 ⇒ 单服分组空转**（挑战 08 的"V1 单服"）；收入 94% 集中在那 370 盟（30 天 $1.45M，盟收入中位 $1577，平均 13.6 个付费者）；**有人买过 ≥$99.99 单笔的盟 199 个 ⇒ $99.99 联盟套上限 ≈ $20k/期 ≈ 盘子 1%，是面子点不是收入点**；~~建议加个人向船长皮肤 SKU~~用户否决（船长没人看）→ **09-23 最终定向：船=联盟资产，但由个人购买叠加驱动成长——盟内买的人越多，船增益越强+外观越好，顶档带特效/发光**（11 文档 §六）。数据支撑：活跃盟 30 天付费人数 p25/p50/p75/p90=6/11/21/28，≥5 人的盟 296、≥10 人 218、≥20 人 98 ⇒ ✅**单价 $19.99（用户定）· 造型永久生效 / BUFF 限时生效** ⇒ 服务端两个联盟维度 int：`lifetimeBuyers`→外观档(永久,落联盟顶层字段) + `periodBuyers`→增益(每期归零)，共用阈值表 **1/3/6/12 人**（$19.99 买家 p25/p50/p75/p90=2/5/11/17，覆盖 92%/68%/~50%/~25%）；首期上限 2655 人×$19.99≈$53k，☠造型永久⇒次期只剩 BUFF 驱动复购、收入必掉；一人限购 1 份/期；退盟不回退计数。**UI（用户嫌复杂后压缩）：删 loadout 整屏（无选套/装备/R4R5），点航道本盟船弹一个窗 = 船大图 + 一条 4 刻度进度(历史累计) + 下一档预览 + 一行本期增益 + 购买者头像 + 唯一按钮"助力 $19.99/已助力"**（10 文档 §7′）。实现=个人礼包→联盟维度计数 int→阈值表解锁外观档+增益值；**外观梯子（用户定）=基础→帆配色变→船体一阶→船体二阶→加特效**，美需=船体贴图 3 张+帆换色+1 组特效（非 5 张整船）。囚徒困境自然消失。☠ 复用坑：`--datasource TRINO_HF` / partition_date 字串 / GROUP BY 必 `--limit`

- ✅**09-24 UI 交互稿已改 v1.2**（x3-project `AIDocs\alliance\mobilization\`，**未提交**，dev_festival 工作区，改前备份在 KB 案子目录 `UI交互稿_备份_20260924_改v1.2前\`）：prototype.js 重写 + route-screen.html + visual.css 追加 → `build_clean.py` 出单文件；headless 14 态 0 报错。☠`build_clean.py` 用 re.sub 注入 JS，**JS 里不能有反斜杠**（注释也不行）。08 策划案文内已升 **v1.2**（船付费形态合入正文，C7=助力计数，C5=BUFF 读取点）

- ✅**09-24 付费点改两档通行证**（11 文档 §六′）：远航 $9.99=个人增益(参赛次数+3/个人刷新+5 演示)+进阶轨+头像框；船长 $19.99=远航全部+**助力船队解锁船只(只有船长计入船队人数)**+名牌+豪华轨；奖励轨按个人功勋三列；升级补差价 $10 待拍。UI 船队弹窗已改成通行证页。**追加：头像框只给船长；公会增益随船只等级递增(Lv1~4→刷新+1~+4，按船长累计人数，取代"按本期人数"⇒periodBuyers 可能不再需要)；UI 定稿=**无子页签**：船队弹窗一页(船+刻度+增益+船长名单+船长专属四格(在奖励轨上方)+内嵌奖励轨+CTA)，点 CTA 开**全屏购买弹窗带「‹ 返回」**(左船展示、右两卡各带价格钮，参考竞品"密约")。**
- ✅**09-24 定名：玩家可见名 =「公会远航赛」**（用户：X3 里联盟叫「公会」，名字按「公会XXX」起）⇒ **所有玩家可见文案「联盟」一律写「公会」**（公会积分 / 公会任务 / 本会排名 / 全会刷新 / 换会…），段位仍叫「黄金联赛」。内部文档、代码、案子目录名仍用「联盟总动员 / union」不改。UI 稿已全量替换（可见文本 0 处「联盟」），公会主页截图上烤死的旧名用 `.guildBannerCover` 盖掉；稿件文件名仍是 `联盟总动员-UI交互稿.html` 未改。

- **竞品原型 = 寒霜启示录（Whiteout Survival）「Alliance Mobilization」**，原图在 x3-project `AIDocs\alliance\mobilization\assets\competitor-alliance-mobilization.webp`（仅此一张；另一份竞品是古风「花园世界」联赛，图在同目录 `garden-reference\`）；UI 稿「竞品参考」页第一张已放寒霜。P2 策划案 71 版说的"参考寒霜启示录"也指它。
- 09-24 主界面删无用信息：滑动提示 / 船队+增益行 / 徽章「第 N 期」；入口待拍"底部 3 + 右上 2 小图标"（X3 惯例 + 两竞品一致，GUI 知识库已记）

### 产出
- **`11_活跃联盟盘点_付费点设计输入_20260923.md`**（09-23，口径+三张表+三条设计建议+复用 SQL）
- **`09_X3_KVK_ZVZ对联盟活动的影响调研_20260923.md`**（09-23 Opus 子代理，A~E 五问带行号）
- **`10_UI交互稿差距清单_对照联赛版_20260923.md`**（09-23，按模块 P0/P1/P2 + 口径残留 + 补稿顺序）
- **`08_X3联盟总动员_联赛版策划案_v1.0_20260923.md`**（文件名未改，**文内已升 v1.1**：09-23 UI 拍板 + KVK 不处理 + 联赛线 key + V1 单服 + 船 2D 全部合进正文，改判记录 #15~#22）。谷歌文档版：v1.0=`docs.google.com/document/d/1jb2QyF4x8KgwLD-5T1GJPRsjx6eMOivG0Z0L9ylPVwc` · **v1.1=`docs.google.com/document/d/1GWEIQ4Okn2cOXmqQGDiF_TO_OAxuM0aKKNSVdyJ25no`**（md→Drive copy 转换，路子见 R:gws_cli）
- **`07_P2联赛最终版_策划案×代码×X3需求对照_20260923.md`**（09-23，搬联赛版唯一依据：三方对照/差异 10 条/丢弃 9 处/文件级清单）
- **`00_交接文档.md`**（09-14 交接给同事，唯一入口，含已拍板11条/待拍9条/开工顺序/9个坑/未验证4条；09-23 头部已加改判提示）
- `05_配置方案.md`（所有字段名已在 tsv 实地核实）· `06_界面与奖励方案.md`（界面以现役 `UIExpdBounty` 为底座）
- ⚠️ `_单文件.html` 内容**停在 v0.3 已过期**，发人前要按 md 重生成

### 工期现状
4 个代码点 + 无脑分组 ≈ **5.5~6d**（工单给 5d，需与制作人确认）

### 09-23 盘点补的程序侧入口
- 接口 / 红点 / 配置入口看 `C:\x3-project\AIDocs\alliance\03-configs.md` 与 `06-redpoint-design-client.md`。
- 我们的交互稿已在 `AIDocs\alliance\mobilization\`（09-23 有 3 个文件处于已修改未提交状态，是在途改动）；**以后迭代直接改那一份，别另起**。

## 🔢 09-24 数值 v0.1（`12_数值方案_v0.1_20260924.md` + `数值\model_v01.py`/`rewards_v01.py`）
- 锚：P2 线上表（E:\P2 client `activity_alliance_competition_*`/`activity_special`：青铜池均值 144/161、个人档封顶 2500、公会档 21000、锁 Arg2 仅 0→200 分、买次数 30 次）+ X3 节日 BP（高级轨 31,044 钻三期同模板、至尊轨 65k~100k 钻）+ Datain 活跃盟 7 日活跃 p10/25/50/75/90=17/22/33/48/60
- ☠ **高段位别抬任务分值**（P2 史诗/传说池均值 206~234）：抬了高段位零氪满勤就刷满通行证；X3 五段统一分值带，只加参赛次数 15/15/16/17/18
- ☠ **挑任务溢价**：参赛次数是硬上限 ⇒ 刷新次数(通行证/船给的)=间接付费加分；防法=任务池分值∝工作量；模型 CHOICE=1.15，敏感性 1.0~1.4 结论只挪 1~3 级
- 通行证远航 6.3x / 船长 9.6x（对齐 BP 下沿）；个人刷新 P2 10→5 让增益有感
- 🔴 待拍：付费买满占分 33~38%（红线字面没破但多次数=多分）；免费盘子中位零氪 ≈$26/期，节奏未定（周常建议 ×0.5）；未查被替代的节日卡册免费产出
- 09-24 复查后 v0.1.1：☠**红线自检要把间接付费路子都算进去**（消费任务每次分 > 普通任务的差额、付费给的刷新次数带来的挑任务溢价），只数"多给几次"会低估（33~38%→39~43%）；消费任务分值压到≈普通均值（100~300）；☠**称号/缺口类门槛按段位各一套**，全段位共用一套只在最低段成立；通行证是全段位共用一条轨，分段位门槛的东西挂段位奖励节点不挂通行证
- 09-24 任务池 v0.2=`13_任务池与积分定价_v0.1_20260924.md`（125 条/47 种类型，含海妖）+`数值\tasks_v01.py`；积分单价 1 分=50 钻(照 P2 1分=25CD=$0.1)，任务积分ROI 普通90/稀有65/史诗55%(照 P2「奖励数值设计42调整」row260+)，奖励ROI 10~15%(P2 目标15~25%)
  - ☠ X3 `ActvScoreTask` 只有「加速1分钟=13分、1钻=1分」和钻价对得上；采集/水手/集结等分值是排名用的，别当钻价 ⇒ 这类用 DailyTask 当天量×倍数(4/12/30)定数量
  - 挑任务类型：`数值\tasktype_inventory.py` 扫 x3-project 全部 tsv 出 214 个 TaskType 的现役用例+数量分布+能不能用；☠数量上限别取 GuideTask/FunctionUnlockTask(终身门槛，航道 350 关就是这么来的)
  - 🟡 海妖地牢 DailyTask 标"已停用"、驯养经验两套价差 4 倍、珍宝舰队只在 KVK 战令用过
- ✅09-24 节奏=照 P2 **两周一期、每期 5 天**（P2 数仓 `v1041.ods_user_asset` reason_id=`union_competition_buy_chance` 按日人数看出：07-21/08-04/08-18/09-01/09-15）⇒ 免费盘子不减半（≈$53/月≈节日 BP 免费轨）
- 奖励正式内容 v1.0=`14_奖励内容_v1.0_20260924.md`+`数值\rewards_v02.py`：P2 奖励角色→X3 有锚道具（英雄经验→冒险阅历/驯养经验、抽奖券→英雄美酒、万能橙→52003 万能传奇信物、CD→钻石≤25%）；☠小格子别放大件（"至少 1 个"会把 300 钻的格子吹到 2,000），`mix()` 已处理；🔴52003 估值未裁定，变贵就同格换保护液
- 09-24 交互稿数值接入：`UI交互稿_验证脚本/export_numbers.py` 只读 import 数值/*.py（tasks_v01/model_v01/rewards_v02）→ 写 prototype.js 的 @@NUMBERS 标记区；数值改了重跑它再 build_clean，禁手改。通行证定价用户改为 **远航 $9.99 / 船长 $29.99（补差 $20）**；🔴12/14 ROI 按 $19.99 算，$29.99 时船长≈6.5x≈远航 6.3x，待数值会话重配或用户接受
- 09-24 任务卡 v2（照竞品 garden-tasks）：品质底板**铺满整卡**（X3 现役 CommonNew/img_cm_bg_blue/Purple/iconkuang_gold），卡上不写任务名，底部积分/功勋；图标从道具表 DK 反查现役图；「刷新中」用新出图 ti_refresh.png。☠JS 运行时拼的图片路径不会被 build_clean 内嵌（其他公会船图一直是裂的）→ 已加第三道内嵌，路径必须写完整字面量。详见 10 文档坑⑧⑨

## ⚠️ 10-08 远端实查（GitLab 权限恢复后）
- 远端**没有任何**联盟总动员/公会远航赛代码分支（只有 09-22 我的 prototype 分支）；09-24 后全仓无相关提交。
- 本地 worktree `C:\x3p-wt-regatta`（feature/guild-regatta-ugui-20260924）**0 提交、51 个脏文件、从未 push**：只有 1 个 prefab `UIActvGuildRegatta.prefab` + Spirits 图 + Text.tsv + AIDocs 交互稿资源，**没有 C# / 服务端代码**。主仓 C:\x3-project 也有一份未跟踪的同名 prefab（09-24 18:12，比 worktree 早 3 分钟）。
- ⇒ 用户 10-08 说「UI 已全部做完、代码可进包」与仓库实况不符，需当面确认代码在谁手里/哪个分支。
- ✅ 10-08 已提交推送：`feature/guild-regatta-ugui-20260924` @ e622d490d32（基 dev_festival 09-23 tip；prefab+7 张 Spirits 图走 LFS+8 个 TXT_GuildRegatta_* 文案+AIDocs 交互稿/ugui 生成脚本，90 文件）。**未提交**：html-to-ugui skill 脚本改动（共享工具，留本地）、.githooks 被 lfs 改写（不该提交）。主仓 C:\x3-project 里同名 prefab/AIDocs 是 17 分钟前的旧副本，以分支为准。用户 10-08：海底探秘主仓残留不用管。
- 10-08 用户定：逻辑代码我们自己写，单独开窗口。开发入口＝KB `X3_联盟总动员\15_万圣进包_开发执行文档_20261008.md`（瘦启动单，只指向 08/07/12-14 不重复内容）。用户随后定：**C1~C12+客户端全做，不切首期**；超出 10-12 的部分排热更，升降段须 11-05 前上线。☠用户明确「之前有文档就别重复」⇒ 新文档只写时间/现状/顺序/指针。。

## 10-08 开发开工拍板 + 跨服骨架（开发会话）
- ✅用户定：分支=`feature/guild-regatta-20261008`（从 UI 分支 e622d490d32 拉，基 dev_festival，worktree C:\x3p-wt-regatta）· 封包后**可热更** · A=**新 ActvType 照 P2 搬**（不复用 ActvBounty）· E=**V1 直接跨服分组**（推翻"单服起步"）
- X3 跨服骨架（子代理读码，行号可复核）：Center `CrossServerActivityMetaBase<TData>`（数据=proto 自动 BSON）；上报照 GvG `UnionActivityMeta.GvG.cs:1404` → `ServerActivityGvGMeta.cs:80` `SendCenterEntityMsg`；阶段定时照 AC `CrossServerActivityACMeta.cs:386-475`（try/catch+幂等）；通知 `CrossServerActivityBasicMeta.SendEntityMessage` + 游戏服回拉照 GvG `PullGvGActivityServerMatchInfosAsync`(:199-248)；兜底 `GetGlobalActivityData`（`activityCross.proto` GlobalActivityData 下一个空号 21）
- 榜：联盟榜 catalog 18 / 个人榜 catalog 12，`RankKey.ID=groupId`（☠**groupId 禁用 0**，0 会被替换成 seaArea）；每组榜要预建（照 `CrossServerActivityRankMeta.HandleActivityRankInfo:89-119`）否则不冻结、邮件无活动名；按段位分奖用 `MailMgr.SendRankSpecialRewardMails(groupID=奖组)`(:288)
- 注册：`CrossServerActivityTypes`+`SeaAreaUnionActivityTypes`；导表 `actvonline_def.py` 进 `CROSS_SERVER_ACTIVITY_TYPES`、☠**别进 `UNION_ACTIVITY_TYPES`**（elif 链先命中会把活动从 Center 抢走）；MetaName 两端同名；条件类模板 `UnionActivityGvGCondition.cs`
- ⚠️联盟榜上报 `UnionRankInfoMeta.UpdateRankScore:442` 不填 serverId，跨服榜要显示服名得补
- ✅10-08 开发进度：worktree `C:\x3p-wt-regatta` 分支 feature/guild-regatta-20261008 本地 4 提交（6ce0b7863d7 配置+协议 / 88444615993 服务端 / baf403908f8 审查修复+客户端骨架），✅10-08 已推远端。号位 ActvType93·tag77·ErrCode1017260-284·RankCfg2093/2094·ActvOnline109401。分组时机=iGame 开始时间提前 PreviewMinutes(60)。剩：客户端各屏 prefab、Unity 编译验证、本地服联调、真奖励/礼包/名次奖配置、MR。进度以 KB `15_` 为准
- ☠X3 热更规则：实体 Timer 回调不能用 lambda（RA1012 分析器报错），用具名方法；RankCfg NeedSendMailReward=0 时 MailID 必须 0（导表拦）→ 自发名次奖的邮件模板放活动自己的表
- ☠活动结束后数据保留（actvEndShowTime）只在 ActvOnline 配了主榜 RankID 且 NoShowRank=0 时才有；跨服结算结果晚于活动结束到达的活动必须配，否则联盟/玩家活动数据已被清
- 🔔10-09 联调切主仓（用户同意）：原现场 = 主仓 detached @f5db0f64969（万圣阿迪娜弹弹乐）+ 64 个 tracked 改动（清单存会话 scratchpad mainrepo_dirty_before_regatta.txt）+ 本地服 sid3080/map3081/csid65（已 stop_gs 正常停）。计划：tracked 改动进 stash「pre-switch-regatta-1009」、冲突的未跟踪旧副本（Prefab/Spirits ActvGuildRegatta）挪 `C:\Users\linkang\x3_mainrepo_backup_20261009\`、主仓切 feature/guild-regatta-20261008、沿用 3080/65 起服。**还原弹弹乐现场**＝checkout f5db0f64969 + stash pop。
- ✅10-09 联调两轮 22 项（手册 `17_`），修 9 处（最新 `42a5464d103`）。☠用户 10-09 定：**远航赛不进普通活动列表，入口 = 主城 HUD 右侧独立按钮 + 公会主页横幅，打开的是独立全屏页、不嵌活动中心**（MainEntrance 不配；OpenActivityPanel 分流）。美术占位：横幅图借 AC、船 4 色未接 DK。入口挂法范式已进 GUI 知识库「活动入口三种挂法」。

- 10-09 客户端任务板 UIActvGuildRegattaBoard 已做+接入口（eb23c409a63 未推），细节/why 见 KB `15_` 文末「10-09 客户端」节；全屏通栏木条必须横向 stretch 关 preserveAspect（GUI 知识已记）；待截图验收+UI 包装。
- 10-10 用户：**跟节日投放无关，做好了就上**（不挂万圣 W3，期末结算不用对齐节日结束日）。

## 2026-10-13 合 df 前置体检（另一会话查的，供合并时用）
分支 `feature/guild-regatta-20261008` 60 笔提交已全推；基于 df 09-23 版本切出，没混进别的分支。试合 df 有约 10 个文件冲突：Display_Activity.asset、ProtoGen/*.bytes、AllTableDataMd5、ErrCode/TEventType/VersionControl、UIAllianceMainPanel.ActivityBanner。
☠ 分支里提交了导表产物（ProtoGen bytes），进 MR 前必须剔掉。配置改了 12 张表，其中 Reward 新增约 100 行、SpecialRewardSettlement 新增 40 行、ActvOnline 新增 1 行(109401)，合之前必须跟 dev/df/qa 三条分支查撞号。
未决：①这期要不要随万圣（10-14 封包）上线，不上的话 ActvOnline 先 IsOn=0 ②升降段结算还没真机实跑。合并交给远航赛那个会话（按 x3-config-merge → x3-config-mr 流程）。

## 2026-10-13 已合 df 提 MR !3603（IsOn=0）
- 分支 `feature/guild-regatta-dev_festival-20261013`（merge commit 88e7651a1c3，父=df ada8dc0d63b + 功能分支 26b2142c51f），MR !3603 → dev_festival，can_be_merged，**待用户点合并**；合后要对 dev_festival 跑 jolt_verify。
- 合并做法：C 盘只剩 40MB，没法检出 ⇒ 用 `git merge-tree --write-tree`（会调 tsv3way 驱动）+ 临时 GIT_INDEX_FILE 换冲突文件 blob + commit-tree，零检出合并；编译/导表才建精简 worktree，用完即删。
- 处理：6 处冲突全是双方追加两边保留；PostProcessData 跳过 TC 类型集合取并集；bytes/MD5/VersionControl 取 df；`generated_ui/*/raw/` 106 个不合入；ActvOnline 109401 col6 IsOn 1→0。
- 校验：12 表双向丢行 0（i18n 218 key 全在，tsv 驱动会把含英文双引号的格改成 CSV 等价写法，逐行比会误报）；撞号 0；Game/Map/Center Hotfix 0 错；本地 ExportTable 三签名齐。**未验**：合并后客户端 Unity 编译。
- 后续：公会主页横幅只有 3 张卡（争霸/AC/宝山龟+远航赛=4 种）；升降段结算实跑等测客户端的同事测完（立即结算会结束本期）。
- 10-13 14:16 用户让我直接合：**!3603 已合入 dev_festival**（merge 8ae6122bc54，109401 IsOn=0 已复核）。
- 10-13 worktree 已清：`C:\x3p-wt-regatta`、`C:\x3p-wt-hwbox` 删除。未提交物备份在 `D:\x3_backup\regatta_wt_20261013\`（html-to-ugui 的 gen_batch/verify_prefab/apply_spec_offline 改动、v4-v14 截图、generated_ui raw、`_tracked_changes.diff`）和 `D:\x3_backup\hwbox_wt_20261013\_media`。**以后远航赛再改：基于 origin/dev_festival 在 C 盘建 worktree（用户 10-13：开发还在 C 盘，只有录屏放 D 盘），先从备份恢复 html-to-ugui 三个脚本才能重建 prefab**；客户端可直推 df，配置走 MR。

## 2026-10-15 正式奖励 + 通行证礼包（MR !3751 → df）
- 占位 786051 全换：公会档 17 组 937001~017、通行证 60 组 938011~938203（=938000+级×10+列1免费/2远航/3船长），Reward 行 16109101~196；生成器 `KB\X3_联盟总动员\数值\gen_rewards_config_v02.py`（读 rewards_v02，幂等，改数值改脚本重跑）。名次奖 9361xx~9370xx 早已是正式内容（备注里的「占位」字样是旧文案）。
- 个人称号节点（Node Owner=1）奖励=0：称号道具/PlayerTitle 未做；服务端 node.Reward>0 才发。
- 礼包 939101 远航 $9.99 / 939102 船长 $29.99（PackType16 照养成手册 220003/4，Tag 2000%/2350% 照节日通行证）。☠**服务端原来根本没建这两个 gift**（远航赛不走 ChainPack/ActivityBoundPacks）⇒ 客户端永远「暂未开放」；已补 `AddNewActivityIds`→`CreateGuildRegattaPassGifts`→`GiftMeta.EnsureActivityPackGift`（giftId=activityId×100+31/32）。
- 🔴待定：①「远航升船长补 $20」没有升级礼包，现在买了远航再买船长要付全价 $29.99（客户端底部文案还写着可升级）②船长 Lv20「远航船长」头像框、5 个称号道具未做 ③功勋商店未配 ④船长 $29.99 下 ROI≈6.5x（文档按 $19.99 算 9.7x）。
- 稀疏 worktree 编服务端：sparse 加 server + client 的 TFWCore/Script/Common、TFWConfig/FrameworkProtos、Packages/com.tfw.protobuf@1.0.1、Scripts/Protos、CSShared、CSSharedHotfix，再跑 `relink_server_junctions.ps1 -ServerRoot <wt>server`即可 `dotnet build GameServer.Hotfix`（15s，0 错）。
- 10-15 用户：**功勋商店不做**（P2 无；功勋已驱动通行证+称号节点）。升级礼包：主表加列 UpgradePackID(tag21)+Pack 939103 $19.99，已买远航时船长卡换成它（MR !3752）；☠付费档位资格必须**下单前**拦（GiftMeta.CheckCanBuyGift→ActivityMeta.CheckGuildRegattaPassBuy），别在发货时拒（钱已扣）。称号5个+「远航船长」头像框交子代理做（照万圣福箱头衔114-116/头像框10096先例）。

## 2026-10-15 称号×5 + 「远航船长」头像框（MR !3753，分支 feature/guild-regatta-title-df-20261015 @03c3a788d8f，未合）
- PlayerTitle 120-124（铭牌 Category=2，无属性）/ AvatarFrame 10098（无属性无虚战力）/ Item 82031-82035、80132（`id|1209600`=14天，先例 80131 至尊盟契14d、82001-82003）/ Reward 937101-937105 挂 Node Owner=1、938203 追加 80132
- ☠ 改 Reward/Node 只改脚本：`数值/gen_rewards_config_v02.py`（含称号组+头像框）；本体行 `数值/gen_title_frame_config.py`（幂等，含 16 语 i18n）
- 美术过程稿 `D:\KB_录屏过程稿\产出-本地化与美术\X3\公会远航赛_称号头像框_20261015\`（_FINAL_可落库 + _预览图.png）；KB 待用户确认后再归档
- 待决：限时铭牌无先例（服务端到期会清 plateId 但不记 TitleWear BI，注释写「铭牌恒为永久」）；头像框不带虚战力 20000（现役限时框都带）；Perk4 文案写「专属称号 远航船长」但实际只有头像框；传说档头衔条因顶饰高、横向只有 510/752
- 10-15 称号=**铭牌**(PlayerTitle Category=2，玩家自选戴)，14 天限时；头像框不带战力；「远航船长」=第 6 个铭牌(125)挂船长 Lv20。☠X3 铭牌是**聊天气泡外框皮肤**：除头衔条 DK_Icon 外，还要 NP_<ID>_self/_other/_map 九宫格图(Display_MiscIcons DK_np_<ID>…, NameplateAtlas) + `NameplateDeco.cs` 三张表登记(sNodeExpand 不登记=不显示)；现役铭牌全永久，限时铭牌到期链路(TitleMeta.OnHandlerTitleExpire)从没走过，要补 BI+客户端刷新。MR !3753 返工中。
- 10-15 晚追加（同分支 @cbb0fe1700b，MR !3753 改名「称号+铭牌+头像框」，未合）：+PlayerTitle 125「远航船长」铭牌（道具 82036，挂 938203 与头像框并存；头像框道具改名「远航船长头像框（14天）」）；铭牌 120~125 聊天九宫格 NP_<id>_{self,other,map} 18 张（DK_np_* 在 Display_MiscIcons exportCode:1 + DisplayKeyConfig 常量 + NameplateAtlas）+ NameplateDeco 三表
- ☠ 铭牌图实为**实底**面板（不是镂空），other=self 水平镜像（同配色）；铭牌 self 图 = 同套 icon_global_*title 气泡图标（同一张美术）。量尺/生成脚本 `数值/build_regatta_nameplates.py`（expand/offset 用现役 11 套反推校准：本体右沿=尖角尖-7px），落库 `数值/register_regatta_nameplates.py`
- 限时铭牌到期收口：服务端 OnHandlerTitleExpire 补 TitleWear(isForced) + 下发 RemoveTitleNtf(reason=6) + 展示变化抛 PlayerBasicInfoChanged（此前头衔/铭牌到期都不通知客户端）
- ☠ MR !3753 推第二笔后单条 REST GET/PUT 一直 500（写入其实生效，GraphQL 可读），mergeStatus=unchecked；本地 x3_mr_conflict_check 对最新 df 无冲突
- 10-15 再改（@f4fe189a589，基于主控合并提交 4ebcc752e80，MR !3753 未合）：125「远航船长」换白金+翡翠绿（白船长帽+望远镜+海图，无舵轮/翅膀），头衔条/图标/NP_125×3/头像框 10098 一套；PlayerTitle 125 品质 4（炫彩，客户端 UIHelper.Skin 4→rainbow；现役头衔全是 3）；82036/80132 底框 DK_Bg_CM_Item5。v1 归档 `_FINAL_可落库\_v1_captain\`，对比图 `_对比_124vs125.png`
- ☠ 绿色主体别用绿幕：despill_alpha 会把翡翠绿压成暗青（修法=alpha 取抠图、alpha==255 像素 RGB 取原图）；改用品红幕后 remove_background 留品红边（excess 73~95），修法=半透明像素 RGB 取最近不透明像素（scipy distance_transform_edt）
- ☠ 主控 tsv3way 合并会把 `|` 合并 key 拆成独立行、带 `"` 的格子加 CSV 引号；gen_title_frame_config.py 再跑会合回去（语义等价，已验 key→文本 0 差异）——无文本改动时别提交 Text 表的这种往返 churn
- ✅10-15 实机测试 9 项全过（礼包下发/升级拦截/升级价/奖励/铭牌佩戴+到期/升降段/下期分组），记录在 KB `17_` 末节。测试现场：主仓在本地分支 `local/regatta-livetest-20261015`，**还原** = `git -C C:\x3-project checkout -f local/regatta-hw-20261014` → `git checkout refs/backup/mainrepo-20261015-wip -- .` → `git reset -q`（恢复 136 个未提交改动），再按需重导表/重编重启 3080/65。
- 🔴10-16 用户要求的两项测试（一个个来，做完逐项打勾）：✅①**升降段全链路**(10-16 五轮全过，含传说不升/降史诗、青铜不降、不满6冻结但0分降；靠测试GM GMGuildRegattaSetLeague 摆段位 !3805，修旧期加分漏洞 !3797)：青铜→白银→黄金→史诗→传说逐级升、各级降，含最高级（传说不再升、传说降到史诗）与最低级（青铜不再降）边界，以及组<6 冻结；脚本 `KB\X3_联盟总动员\升降段细测_20261016.py`，记录 `升降段细测_20261016_log.md`；②**多服跨服分组**：起第二个游戏服（另取服号，隔≥10）连同一 Center，两服公会按段位混组、组上限 12、跨服榜/结算正确。⚠️10-16 A 轮发现疑似 BUG：换期后部分联盟加分仍上报旧期组号（Center rankKey.ID=上一期组）⇒ 先查修再跑。
- ☠10-16 我在 !3808 里给 BtnHelp 又加了一个 OnBtnHelpTrigger（Auto_UIActvGuildRegatta 已自动绑定同名方法 ShowActivityRuleInfo）⇒ df 客户端 14:31~15:45 编不过（CS0111），30ed5811a27 修。教训：**客户端 .cs 进 MR/直推前必须在 Unity 编译过**（AI 审查只看 diff 不编客户端）；先 grep Auto_<窗口>.cs 看按钮是否已自动绑定。原来「!」点不动的真因 = 109401 没配 ActvRule，不是没挂点击。
- 10-16 主界面改：航道刻度 0→领先者下一档线性 + 最多 4 宝箱（间距≥150px）；本盟航道固定置顶、其余实时排名、名次/升降提示用真实名次；分数框 180×58 居中；横幅勋章与「!」±185 对称（222c98d1bbf）。待定：「去做任务」按钮仍盖第 4 条航道分数框。
- 10-16 排名页（全部已推 df）：个人榜领奖台/列表分数图标=功勋金币（代码里按图名 img_regatta_merit_coin 找已加载 sprite，不注册 DK；公会榜行图标也换）；称号徽章放大+传奇(5档)背后旋转呼吸光芒（复用 img_regatta_podium_glow）；领奖台三张图加高 45%（取无装饰单行纵向拉伸，脚本思路见本条，过程稿 D:\KB_录屏过程稿\产出-本地化与美术\X3\公会远航赛_领奖台加高_20261016）。⚠️ spec_rank.py 的领奖台尺寸未同步（重建 prefab 会回退，重建前先改）。机器人没名字=从未登录、Center 无名片，非 BUG。
- 🔴10-16 待做（用户已定方向）：①个人榜改**公会内排名**，档位 1/2-3/4-10/11-20/21-50，方案=RankType 16 本服盟内榜（新 RankCfg catalog16 + 写分 ID 改 activityId + 联盟 OnAddActivity 登记映射 + ApplyGuildRegattaSettle 发奖 + Center 去掉个人榜，详见子代理调研结论）；②名次奖**只给养成线**（不要外显/头衔/红包，第1名别太好）；③可选：领奖台卡内加头像/公会旗；④列表行要不要再缩小待用户定。
- 10-16~19 进展（接上条待做）：①公会内排名=**没走 RankType16**，改成沿用跨服榜 + 每盟一张：Center 联盟进组时用 IdGenerater 分配 `personalRankId`（协议 GuildRegattaSignUnion=13 / GuildRegattaUnionData=15，联盟镜像下发），写分/拉榜/结算/删榜都用它；**第一版「组号×联盟号」拼算被 AI 审查打回（两个 64 位拼不出唯一值会撞榜）**。MR !3856 第二版 b5066ce53dc 待审未合（等审后台任务被内存回收）、本地服未实跑（32230 在线不能重启 3080）。☠protogen-cli（server/Tools/ProtogenCli/bin/Debug/net8.0/protogen-cli.exe）会重写 ~240 个生成文件 + msgid.def/VersionControl/FrameworkProtos，且多行注释会丢 `///`——只留 `client/Assets/Scripts/Protos/activityGuildRegatta.cs`（CSSharedHotfix 那份是死文件），其余 checkout 还原。②领奖台头像/公会旗（7081ce1）+ 名字去前缀/勋章挪头像右下（2f5099c）+ 排名页规则长条改右上「!」开段位说明页（81f6243）+ 主界面宝箱只画本盟航道/即将升段挪名次右侧（6efeb2a）都已推 df。
- 🔒10-19 奖励 v03 定稿（用户逐条拍板）：**功勋≠铭牌**——功勋节点只点亮军衔图标（功勋页本来就自动点亮），撤 Node Owner=1 的 5 个军衔铭牌节点（120~124/82031~82035 留表不投）；**铭牌**只两处：船长通行证 Lv20「远航船长」125 + 个人榜前 3「远航之星」126（14 天，道具 82037）。**远航宝箱 1291~1295**（青铜~传说，随机抽一样，只放信物以外养成；传说箱含万能传奇信物；同箱普通选项单抽价值摊平、Ⅱ~Ⅳ阶蓝图当低权重大奖；期望 732/1139/1609/2115/2508 钻）。名次奖=万能传奇信物（青铜只第1名…传说1~50全有）+ 本段位宝箱 3/2/2/1/1，**第1名 青铜≈$8 / 传说≈$20（用户口径）**；名次段 1/2-3/4-10/11-20/21-50。公会档 4/8/11/13~16 换宝箱（换掉饱和的Ⅰ阶蓝图、偏囤的保护液）。不放：指定英雄信物/异国美酒/海妖碎片（付费主卖点）、远古觉醒宝石（用户否）；渊海秘币目前 100% 付费渠道，只放史诗/传说箱少量。生成脚本 `数值\gen_chest_rewards_v03.py`（幂等；☠重跑 v02 会覆盖公会档/Node，之后必须再跑 v03）。配置 MR !3951 待合（**先等客户端宝箱图标+铭牌126资源进 df**）；奖励页无个人节点时隐藏分页 8663af59ca1 已推 df。数据依据：船只饱和度（木板/金属/Ⅲ·Ⅳ蓝图缺，Ⅰ/Ⅴ强化石饱和）+ 付费 Top10（英雄线为主），分析脚本在会话 scratchpad `ship\`、`ana\`（未归档）。☠木板单价 UNIT=300 来源不明，可能偏高。
- 🔧10-19 任务池三轮（全已合 df）：!3965 三档向 P2 靠（普通 90 分·量×1.5 / 稀有 210 分 / 史诗 300 分·量×0.6，P2=GSheet 1vt4Dhf「奖励数值设计42调整」row261+，快照 `数值\p2_gangsport_task_pricing_r42_snapshot_20261019.json`）+删地牢5001~5003（☠服务端无加进度代码，抽到必做不完）/220001 海鳐碎片+新增金属/低温蜡烛；!4010 删觉醒297、好感度去史诗档；!4014 方案A 集结450等级按池固定（9312=3级16/60/130、9314=4级20/80/170；☠数仓 JoinRallyBattle 显示大家开自动集结打6级，原2/3/4只完成率58%+）、礼包901每池一价位三档买1/2/3个；!4016 修价位档：☠**PackPrice 档ID≠价格顺序**：105=$4.99/107=$9.99/111=$19.99/112=$29.99/116=$49.99/115=$99.99（原 v0.1 备注 $0.99… 实填 107… 一路错）；901 计数按ID顺序遇更贵即停⇒116 单笔 $49.99 记不进。网页=`任务池总览_20261019.html`（生成器 `数值\build_task_overview.py`，读 origin/df）；每类任务单价 `数值\task_unit_value_20261019.json`。加速口径用户定先不改（800钻/h；实测礼包成交约 $0.32~0.42/h，记账价虚高）。待决：731 计数类型用错（记当前关卡+按航道分，应改730）、竞技场18次/8h 超每日上限15、护送3次/24h 超每日2次、劫掠4次/24h、宝山龟只一三五开；木板单价 UNIT 300 vs 纯包 50 冲突；低温蜡烛无价格锚（策划参考价0.01钻→ROI 15~75×）；声望/船只装备/升级建筑 ROI 仅 3~18%。
- 🔧10-20 !4023：删竞技场挑战700/宝山龟960、护送1100/劫掠1102删低档高档4次（☠每日2次，ActivityTransportCondition 每日清零）、731→730 累计通关；配置工作区 C:\x3p-wt-regatta-rw 已被别的会话清理移除，新工作区 C:\x3p-wt-regatta-r4。养成道具单价改直购价（木板50/金属125/阅历0.01）。待：按完成率重定数量+积分（积分曲线 90+207×(ln0.275−ln完成率)，品质按分档 <150 稀有/150~250 史诗/≥250 传说），之后用户按行为趋势加 BUFF/DEBUFF 倍率。

## 10-20 任务池第五轮（完成率定数量+积分）
- 脚本 `KB\产出-数值设计\X3_联盟总动员\数值\gen_task_round5_v07.py`（读 task_completion_20261020.json，幂等）；本地提交 f1ca7079256 @ C:\x3p-wt-regatta-r4 分支 feature/regatta-task-round5-df-20261020，**未 push**，等用户定 BUFF/DEBUFF（填脚本 MULT）后一起提 MR。
- 为什么积分大多还在 90/220/300：数量本来就按目标完成率调，曲线在目标点就是标准分；只有「数量=1 也到不了目标」的行才会偏。
- ☠ 参与率封顶行（json note「不可达」：木板/海妖集结/蜡烛/船装/驯养/神秘金属）不能按完成率给分——低完成率是没人玩不是难，第一版给了 6 块木板 250 分；改为按时限标准分。
- ☠ 三档递增循环 plan=[数量,积分]，解包顺序写反会把数量拉成积分（50→251）。
- 预览：`build_task_overview.py` 支持环境变量 X3_TASK_REF / X3_TASK_BEFORE / X3_TASK_DIFF_NOTE，指本地提交出对比页；产物 `任务池总览_20261020_r5.html`。
- 10-20 第六轮（取代 v07）：`gen_task_round6_v08.py` 自包含（完成率+倍率+三档递增，幂等，可从 7c2489f7b72 起跑）；用户定倍率 白嫖点一点0.6/白嫖花时间0.8/普通消耗1.0/值钱消耗1.2/约会抽卡+招募英雄1.4/重要付费物品+付费1.5，品质跟着积分变=用户确认OK。本地提交 a5611e8df13（未push）；网页 `任务池总览_20261020_r6.html`（builder 加 X3_TASK_MULT 出倍率节；QN 改为 稀有/史诗/传说）。
- ☠ 没数据的行别乘现值倍率（重跑会连乘）：基础分按时限标准分/付费价位分重算，才幂等。
- 10-20 网页加「阶段奖」节（builder stage_section：公会累计档价值+宝箱期望+段位线+积分节奏前后）；礼包标签保留 $ 价（fam_label 只换数量）。任务改完自然节奏≈旧×0.78~0.81，门槛是否同比下调待用户定。
- 10-20 网页加「个人阶段奖」节（pass_section：通行证20级100~4400，三轨价值+礼包ROI 远航$9.99 538%/船长$29.99 613%）。用户：公会档变难OK；个人侧（通行证/个人下限/军衔）是否×0.8 待定。
- 10-20 个人侧×0.8+通行证按段位加档：配置脚本 `gen_pass_league_v09.py`（Pass 5组 9351~9355=青铜20/白银21/黄金22/史诗23/传说25，前20级共用奖励，新档Reward 938211~938253 行号16109801~818；Node个人下限140~1200；军衔×0.8）=本地提交 832b027b7a6 @ C:\x3p-wt-regatta-r4（在第六轮 a5611e8df13 之上，均未push）。代码 GetPassGroup(main,league)=PassGroup+段位-1、没配回落 = 03c5ac4b7d1 @ C:\x3p-wt-regatta-pass（分支 feature/regatta-pass-by-league-20261020，未push；GameServer.Hotfix 0错，客户端离线csc新增0）。☠代码必须先于配置进df。
- ☠ Reward 表末列(14)=行号副本，备注在列11；克隆模板行别把备注写进末列。☠ 个人下限按现值反推会撞号(1500→1200=原1200)，按 Score 反查原值。
- 网页 r6 现有节：基础数值文档(basic)/行为倍率/阶段奖/个人阶段奖(5组)/前后对比/定价… builder 用 X3_TASK_MULT=1 X3_TASK_REF=<提交> 出。
- 10-20 用户：「确定版本写到html，不需要表示改动」⇒ 确定版=`KB\产出-数值设计\X3_联盟总动员\公会远航赛_数值确定版.html`（builder X3_TASK_FINAL=1 X3_TASK_REF=<提交>：只出 基础数值/行为倍率/公会累计档/个人通行证/任务ROI/各池，去掉前后对比/建议/节奏/变更记录/决策备注）；r6 页=过程稿。☠以后给这个案子出页默认出确定版。
- 10-20 用户：个人侧门槛不打8折（c1d53347721 退回；通行证仅保留按段位加档，加档每级+300，传说25级=5900）。
- 10-20 审查修正 b2f72bc8433（v08 内）：删竞技场胜利710（断崖在每日5次免费=逼买）；捐银币 5000/10000/20000 按标准分；售卖8h 170万；囤货道具（木板/金属/蜡烛/驯养）去8h档、24/48h 数量按直购价反推到同品质目标ROI（稀有90/史诗68/传说60%）。☠囤货类别按参与率定数量=有囤货白拿高分。
- 估价口径：UNIT=直购成交价（信物1000=0.5个/$成交众数，非与史诗信物混淆）；加速800/驯养0.03 是面值/策划价的例外。跟现役战令比 ROI 必须同口径（后台 agent 在算）。
- 本地提交链（r4，均未push）：f1ca→a5611(第六轮)→832b(×0.8,已撤)→c1d5(撤×0.8)→b2f7(审查修正)。代码 03c5ac4b7d1 @ wt-regatta-pass 未push。
- 10-20 战令ROI对比（同直购口径，子agent）：远航档5.88x≈巡游/尼罗/马戏高级轨5.81x；船长两轨6.30x，现役合买1.8~8.6x（马戏8.61/周年巡游7.21/尼罗6.27）⇒正常中上。唯一偏高=船长轨万能传奇信物52003 14个/期（现役最多9=元旦/深海，巡游类3），待用户拍板。审查者「传奇战令22x」同口径实为2.8~5.2x；护航令主体战旗1250/秘币1143无锚不可比。
- 10-20 4f309de902b：囤货道具8h档恢复（用户「80分档还是可以保留」，按价值：木板160/金属62/蜡烛50万/驯养17万）；船长轨信物14→9（L10/L15 3→2、L20 6→3、L25改钻5000，每少1个补1000钻）。
- 10-20 代码已直推 df efd0ae26f9b（通行证按段位取组；GameServer.Hotfix 0错，客户端离线csc新增0；未本地服/Unity实测）。配置 4f309de902b 仍未提MR。
- 10-20 任务图标：`extract_task_icons.py`（prefab IconLib 子节点 sprite + 代码 TASK_ICONS + Item.DK_Icon 道具图 → task_icons.json）；确定版网页加「任务图标」节。待改：730 没配(731→730 遗留 bug，显示爱心)→nav；450→beast；466→silver；440 全显示钻石→建议读 Item.DK_Icon；444 书本→信物图；432 治疗用双刀盾牌需新图。等用户过完再改代码。
- 10-20 9f466bc6d05：删珍宝舰队护送/劫掠(KVK才开)、开拓航道(爬塔)、集结击败N级海兽(代码只算恰好N级)；海妖类保留(用户定)。池行数 9311/9313=99, 9312/9314=38。
- 10-20 任务要求取整（<10不动/10~99取5/100起取10，史诗传说池=基础池最终×1.3再取整；☠读回旧值会二次压缩→已改幂等）。
- 10-20 345af498e5e 海妖集结 7/15/30（用户嫌太简单）；03194678cb2 商店类只留「售卖赚金币」（删涨价/闲聊/打折/制作）。图标：用户要求每类专属、付费≠钻石、黑市别用酒杯 → 子agent找现成图写 task_icon_candidates.json。
- 10-20 任务图标一类一图已直推 df ef9d60f42ab：`gen_task_icon_lib.py` 往 UIActvGuildRegattaBoard.prefab 隐藏 IconLib 加 tt<类型>/it<道具> 节点（克隆 speed 节点，sprite fileID 21300000 + guid，不注册DK），代码 SetIcon(target,cfg) 按 tt/it 取、缺回落 daily。验证法=prefab 临时拷进主仓 Assets/_tmp_iconcheck 用 unity_bridge_exec 加载数 sprite 非空再 DeleteAsset（37/37）。选择：声望用备选(72px)、击败海兽暂用 NewsNoAtlas/monsteravatar_2；美需6类=击败海兽/黑市售卖/海妖集结/售卖金币高清/招募水手/声望高清。
- 10-20 配置：+同游票任务(b38e749e61d，倍率1.4，个人池15/50/70)；删招募英雄(6064a7be5b4，超上限)。配置仍未提MR。
- 10-20 ROI校正(用户：海妖/黑市ROI不正常)：海妖集结积分锁40/60/80(PTS_FIX，数量7/15/30不动)；黑市鉴定进HOARD按价值70钻/次→55/180次；黑市售卖删(每单≥5鉴定、数量提不上)。IconLib 的 tt620 节点留着无害。其余>2x偏离(英雄升级/赠礼/约会8h/拜访/阅历/声望/采集/信物/售卖金币)待用户定。
- 10-20 史诗信物→稀有8个140分(8h)/史诗20个240分(24h)（LIMIT_FIX+PTS_FIX+按/个定量）；捐银币删传说档；采集按单队伍满采500/1500/3000（代码：每支队伍收工结算时累加分钟，多队伍叠加）。
- 10-20 fe5cbe67a50 删升级英雄(与使用阅历重复)、拜访点赞只留8h(3位50分)。
- 10-20 +消耗传奇英雄信物(参数4=Hero.Quality传奇)5/10/20个 140/240/360分(41c5de8204a)；图标信物按品质分 tt444q3/q4，df 37ec7bf763f。
- 10-20 联盟池覆盖个人池全部任务（v08 CLONE_SRC：个人有联盟无的类别克隆，ID=联盟前缀+个人后三位+500，数量积分同个人；9312/9314 各92行36类；帮助+捐银币抽中占比15.9%→11.1%）。
- 10-20 击败海兽图标=1级集结海兽巨口食鱼2D版（Unity渲染→GRFal重绘→flood去背景），df b89bb582944；做法归档 KB\产出-本地化与美术\X3\远航赛_任务图标_海兽_20261020\_目录说明.md。任务条件=集结击败地图集结海兽(任意级,参与者都+1)；建议规则说明补「需通过集结」未做。
- 10-20 个人榜名次奖宝箱 3/2/2/1/1→5/4/3/2/1（gen_rank_ladder_v10.py，b8296a7a77d；v03 NCHEST 同步），信物/称号不动。
- ✅ 10-20 数值定版 MR !4047 已合 df 8bdae641910（AI 审查无问题，自合）。!4045 因 df 同时改 Reward 被 GitLab 判冲突→关闭重做。远端任务表/通行证表与评审版逐字节一致。确定版页已改从 origin/dev_festival 出。
- ☠ 提 MR 一律在 df 最新 tip 上**从头重跑**脚本（v08→v09→v10）而不是搬本地文件；重跑暴露过 3 个被逐轮叠加掩盖的 bug（拜访8h回旧值/克隆了数据规则删掉的行/克隆行没继承 LIMIT_FIX），判据=与评审版 cmp 逐字节一致。
- 待办：规则说明补「击败海兽需通过集结」（用户未定）；美需 5 类（黑市售卖已删→实为4类：海妖集结/售卖金币高清/招募水手/声望高清）；本地服/真机未验通行证按段位与图标。
- 10-20 美需图标全部 GRFal 2D 重绘落地 df 81399a777cb（海妖集结 sirenrally/售卖 sell/招募水手 sailor/声望 prestige + 海兽 seabeast），KB 归档同海兽目录。导表 #1026 FLOW=new 处理 !4047 合并提交 → SUCCESS。
- 10-20 审查修正 MR !4052（e55e87d86e4）：约会抽卡进 HOARD_UNIT 800=472钻/抽 → 15/50/75次；船长轨保护液减半 8→4(传说11→5)补钻，官方面值口径船长档 20~26→16.6~20.4倍。网页通行证节加「官方面值口径」列（道具表钻石价格列；保护液表内为空→按审查口径15000）。传奇信物/同游票补估价。
- ☠ Reward 同一 RewardID 的行号必须连续（gdconfig/Tools/table_exporter/def/reward_def.py 校验，导表直接报错）⇒ 给旧组加行要么整组新建（新组号+连续行号、引用方改指），别往旧组插新行号。
- ☠ 本地导表和 commit 别用 `;` 串：导表失败照样提交过一次（已 reset 作废）。必须判三签名+0报错后再 commit。
- ✅ !4052 合 df fed079be57a（审查无问题），导表 #1028 SUCCESS FLOW=new。
- ✅ !4056 删使用永生玫瑰(DROP_FAMS 440:1022)合 df b097e0f7fad；导表 #1033 FLOW=new → 见下一行结果。☠ADD_ROWS 同游票模板行是 9311028 玫瑰行，已删——若从无同游票的基线重跑需换模板。
- ✅ 导表 #1033 SUCCESS（!4056 删玫瑰）。
- 10-20 22:00 定时实机录屏**未做**：Unity 一直在 Play（30978 由别的会话 21:23 登录，之后无操作），按 W:x3_shared_client_temp_record 规矩 22:00~23:06 每 2 分钟查、始终在 Play ⇒ 不叠加不退 Play，汇报用户。已备好：需临时覆盖的只有 4 个干净文件（Board.prefab/Board.cs/GuildRegattaUtils.cs/客户端 ActivityMeta.GuildRegatta.cs）+10 个新图标文件，另 4 个远航赛文件主仓有在途改动（Reward.prefab/Rank.cs/RankReward.cs/服务端 ActivityMeta）不碰、服务端不用重编；离线 csc 新增 0；清单在 scratchpad rec1020\overlay.txt。开期流程=17_ 手册：Center `GMDeployAsArkByCfgId 109401 7200 3080` → 撕票 → Center `GMGuildRegattaMatch` 跳预告期；多看图标=重开期整板重抽（逐格刷新有 5min/1h 冷却）。
- 10-21 段位跨期/合服结论：段位存联盟文档 `ServerUnion.unionactivity.guildRegattaLeagues`（key=主表 LineKey，值 league/rank/lifetimeCaptains/settledActivityId），活动自然到期 Center OnActivityTimeEnd→Settle 写回；后台提前撤期=不结算段位不变；改 LineKey=全员回青铜。合服模拟（只服务端、不碰在用的 3080）：AST 抽 `server/Tools/x3tool/x3tools/db_merger_server.py` 的 onHandleServeUnionDocument+onPostProcess 原样跑测试公会真实文档（含重名改名分支）+BSON 往返 ⇒ guildRegattaLeagues 与 unionactivity 整块逐字段一致，只改 members/basic（服号、重名）。脚本 scratchpad mergesim。未覆盖：合服发生在一期进行中（建议期与期之间合）。
- 10-21 KVK/ZVZ 影响复核（子agent，df 2bf201320ed）：不搬服不锁盟，远航赛全链路无 KVK 判断（Center 结算注释「KvK 暂停分支删除」，09-23 用户定不特殊处理）；跨服地图采集/集结海兽/海妖集结照样回推计数，KVK 回声怪不计「击败海兽」；段位无 KVK 重置。风险=分组不看 KVK 状态+「0分先降」不公平→建议排期避开开战日(第6天)或结算加保护；BaseActvID 互斥会反杀 KVK、ExcludeActvIDs 无人读。旧调研=KB 09_X3_KVK_ZVZ对联盟活动的影响调研_20260923.md。
- 10-21 用户定：KVK/ZVZ 不做任何处理（不加不降段保护、不改排期规则）。规则说明补「击败海兽需集结」也未要求，暂不做。
- 10-21 12:30 定时录屏又未做：Unity 仍在 Play（30978 由别人 11:18 登录、之后无 GM），12:29~12:59 每 2 分钟查始终占用 ⇒ 停下问用户是否可退 Play。覆盖清单与昨晚相同（df 6de72ac4bd3 复核）。
- ✅ 10-21 实机录屏完成（用户「你开录啊」后退了别人的 Play）：成片 `D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\实机测试_20261021\验收_任务板.mp4`（259s/23 段，三期共见 27 类任务，14 类点开详情，图标全对、删的任务未出现、联盟板出现个人类任务）。脚本 `KB\产出-数值设计\X3_联盟总动员\实机测试_录屏_20261021.py`（board_list/scroll/click_tile 反射 OnTileClick、new_period 重开期）。收尾：活动实例已删、主仓 4 文件 md5 还原+10 新文件删、git status 350、本地服配置全还原（含别人的 ActvOnline）。
- 🔴 10-21 发现：df 上 109401 **IsOn=0**（10-13 合 df 时为不随万圣上线设的）⇒ 导表 actvonline 把 IsOn=0 行整行剔除，ProtoGen 里从无 109401（12 个版本都没有）⇒ **iGame/后台部署前必须改 IsOn=1**，否则「activity config not found」。录屏是本地临时 IsOn=1 导表喂的，未提交。待用户定何时改。
- ☠ 本地服坑：①别的会话会把 client/三份 bin 的 ActvOnline 换成别的分支版本（10-20 20:48），开活动前先查 CActvOnline.I(cfg)；②x3_local_cfg_sync 不更新 CenterServer bin，要手拷 bytes+AllTableDataMd5 行（本地清单是 LF，别按 CRLF 拆）并重启 Center（停后等≥45s，Start-Process 照原命令行、cwd=bin）；③unity_bridge_exec 设 isPlaying=true 不生效，用 `unity_bridge.py call manage_editor '{"action":"play"}'`+unity_focus；④UIBase 没有 transform，找 ScrollRect 从 tile.Go.GetComponentInParent。
- 10-21 任务板去角花：q1/q2/q3 底板+详情面板四角装饰去掉并改圆角（用户「本来的框体带点圆」），拼补版 df 379aa6bc4fd 被用户嫌糊→AI 按原图重画、用户「都行」取 B 候选，**现行 df 7218c4ae172**（原地换 png，guid 不变）；做法/坑=KB 产出-本地化与美术/X3/远航赛_任务框去角花_20261021/_目录说明.md。
- 10-21 !3856 续做（用户「改，没问题」）：worktree `C:/x3p-wt-regatta-3856`（分支 local/regatta-3856-rebase，sparse+13 条 junction 可编译）：合入 df 最新 fac2dc1ae58（原分支落后 2032 提交，零冲突）+ 修审核意见 53ecef0611b（personalRankId<=0 跳过加分打 Warn；客户端拉榜判断补括号），GameServer/CenterServer.Hotfix 编译 0 错，已推回原 MR 分支并 close/reopen 重审。⏳**本地服实跑未做**：协议字段在主程序 cspb，需整服重编重启；本地服 Center 今天 14:30 被别的会话重启、16:41 还有登录 ⇒ 要先问用户再动。

- 10-21 109401 IsOn 0→1：用户「可以打开了，但是要部署出来才出现」；MR !4151 合 df(70420e88c2f) + 导表 #1077 SUCCESS FLOW=new。TimeCycle=0 ⇒ 不进 CrossServerActivityTypeTimeCycleIds（actvonline_def.py `if timeCycle != 0`），不自动开，只在后台/iGame 部署后出现。☠jolt_verify 回「任务不存在: excel」= 没触发，回落报别人 lastBuild，改直触 Jenkins；trigger_build 只等队列 5 分钟，超时≠失败，继续盯 queue item。

- 10-22 动效 P0 + 实机反馈全落 df（8d6370282eb / c7fe22f3d5d）：领奖飘分飞页签、任务完成弹出、船前进 1.2s+积分滚数、名次翻牌、升降段砸下、宝箱可领弹一次；船随浪摇+航道水面流动层（AI 画同画风海面→去横纹→横向无缝→只留高光 alpha，RawImage UV 滚）+船体水花（AI 画白浪圈，阶段船单独对位 28,54/180x32）；点船缩放 BUG（ButtonScale 绝对缩放→FitStageShip 同步 normal/pressed）；一屏 ≤2 宝箱且两档 ≥40% 航道（分段线性刻度）；宝箱浮窗按个数收窄（UIActvACRewardTip 通用模式）；不升降段提示文案改「段位不变」（MR !4264）。多语言 MR !4255/!4258?/!4262?（24 报错补13语、铭牌文案、刷新提示缩短、63 文案 161 格长语言压短）。
- ☠ 验收教训：①x3_game_rec 录 540 宽、实际 ~16fps，缩略拼图看不清动效 ⇒ 录 1080 宽、按 帧数/时长 取帧、全分辨率裁局部看；ScreenCapture 截图是正的，录屏帧要 flip。②用户同时在用 Unity 时别跑自动脚本（互相点乱）。③代码画的特效（尾迹/波纹）显假 ⇒ 用 x3-media 出同画风图。④AI 图自带逐行亮度横纹，提高光前先按行去趋势；UI 图导入规则强制 Clamp，UV 滚动要运行时 wrapMode=Repeat，否则边缘拉成横线。⑤SaveAsPrefabAsset 会改别处字段（TargetGraphic 清空、MaxSize 变）⇒ prefab 加节点用 YAML 精确插入。⑥本机 ASTC 推荐导入极慢：临时让 recommend.py 起不来即回落旧档（本机已改 recommend.py 第3行 sys.exit，测完要还原 + git checkout 被改的 .meta）。
- 10-22 晚 积分 BUFF + 一批界面（全落 df：配置 !4266/!4269/!4270，客户端+服务端直推 c60f62b2e66）：公会榜名次奖改段位宝箱为主、名次细分 1/2/3/4~6/7~12（`数值/gen_union_rank_v04.py`）；船阶段 ScoreBonus 全会任务积分 +5/10/15/20%（船长本人 CaptainScoreBonus 列保留=0，用户撤了；`数值/gen_score_buff_v05.py`）；服务端 FinalScore(base,class,active,extra) 相加不连乘，个人=公会同记；任务板写实得分「(+N%)」、领奖飘「加成 +N%」（取领奖时按配置算的%，☠别拿实得分反算：50×1.35=67→34%）；主界面不显示加成（用户否）；史诗段位改紫（`KB/产出-本地化与美术/X3/远航赛_史诗段位改紫_20261022/`，HSV 平移+中心船徽椭圆保护）；船长标识=个人榜勋章+橙金名（亮金在领奖台米黄卡看不见）；☠本期分组早于公会内个人榜 ⇒ personalRankId=0 个人榜空，新一期才有。验收/展示录屏脚本 `实机测试_积分BUFF验收_20261022.py`、`实机录屏_优化展示_20261022.py`（成片 D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\优化展示_20261022\）。
- ☠10-22 坑：①Bash 工具吃反斜杠（python heredoc 里 '\r\n'/'\' 会坏）⇒ 用 chr(13)/chr(92) 或 Write/Edit 工具；②飘字克隆的模板 Text 开着 BestFit ⇒ 主数字被压小，克隆后必关 resizeTextForBestFit；③自动化点任务格：同一格再点一次=取消选中，主按钮无效；④Unity 设置 ScriptCompilationDuringPlay=0（Play 中改 .cs 当场重编易卡）⇒ Play 中改动先放 scratchpad/stage，退 Play 后按原文件换行风格落回；⑤YAML 插节点后必 `git diff --ignore-cr-at-eol` 看删除行=0，10-22 插 CaptainMark 留了一行残片「nitMultiplier: 1」。

## 10-23 船前进动效定稿（用户四轮纠正）
- 最终口径：本盟加分回航道 → 船停 0.35s → **只有船自己往前开并停在前面**（船头上扬+起伏+到位轻晃），**航道/宝箱/别家船/水流都不动**；船头不越过前方宝箱；切子页时船悄悄归正中。
- 被否：①船冲出去再回正中（=「退回」）②航道跟船一起滑（「很奇怪」）③镜头滑动表达前进（小分差只动 2px=「船没动过」）。
- 坑：开页会连刷两次，第二次 PlaceShip 的 DOKill 会掐掉船动画 ⇒ mSailTo 守卫。SeenState 只在窗口打开时读，测试要先关窗口再改 PlayerPrefs。
- 上一轮公示：只做了「本期功勋」(期末展示期)；新一轮开启时的「上期结算弹窗」(差距清单#93)和上期全组榜都没做，本会上期段位/名次服务端有(GuildRegattaLeagueHistory)但没下发。

### 10-24 前进动效补强（本地未推）
- 加分前进：船上方金色「+N」跟船走（☠航道 290 高、列表有 RectMask2D，飘字出航道上沿会被裁⇒压到上沿下 40px）；船尾沿途丢浪花圈（Fx_Trail，挂航道不跟船）；起步船尾/到位船头各溅一圈
- 积分滚动与船同拍：停顿 0.35s 不滚 → 航行 1.7s 滚完 → 胶囊弹一下；☠RefreshLanes 每次先写终值，停顿期再刷新会闪终值⇒本盟积分 IsTweening 时不覆盖
- 宝箱可领弹跳延到船到位（hold+sail*0.9）；用户 10-24 否「可领取」提示（领取要切窗口）；宝箱弹跳时机未实测
- 已有未记：任务板领奖飘分飞「远航赛」页签（PunchRaceTab）
- 10-24 积分滚动加强调（用户「太不明显」）：滚动时整个 Img_Score 胶囊放大 1.25 + 数字变 BUFF_COLOR 亮绿，到位冲一下回弹恢复原色。☠只放大 Txt_Score 会压左边舵轮图标；☠原字已是金黄，变金看不出
- 10-24 全流程展示 HTML（单文件 3.5MB，视频 base64）=`KB\产出-数值设计\X3_联盟总动员\公会远航赛_全流程展示_20261024.html`；重录=`实机录屏_全流程_20261024.py <aid>`（每功能一段 clip）→ `全流程展示_html.py` 拼页。☠已报名号 Show<Join> 不弹（报名段录不到）；☠规则窗 close_all 关不掉会压到退出后；🔴游戏内规则说明 TXT 仍写「联盟」（定名应为「公会」）
- 10-24 df MR !4337（feature/regatta-motion-ended-df-20261024 @c12c33fdd55，worktree C:/x3p-wt-regatta-df1024，5 文件：主界面.cs/Motion.cs/SeasonMerit.cs + Board/Merit prefab）can_be_merged 待合；master 缺 df 10-21~22 远航赛 20 笔（含服务端船阶段 BUFF），单搬本次编不过 ⇒ 待用户定是否整批搬 master。主仓未提交的「公会内个人榜」审核修复（personalRankId proto/服务端/RankReward.cs/Reward.prefab）不是本次内容，未带。☠Git Bash 里 sparse-checkout 规则以 / 开头会被改写成 C:/Program Files/Git/…，要 MSYS_NO_PATHCONV=1 + -C 用 C:/ 路径

## 10-25 远航赛整批搬 master（用户「看看运动会的改动，提交MR到master」）
- 别名：用户说「运动会」=公会远航赛/联盟总动员（源自 P2 帮派运动会）。
- 范围：master↔df 分叉点 10-21，df 独有远航赛 25 笔（7218c4a~c60f62b + !4337）整批搬；分支 `feature/regatta-1021-1024-master-20261025` @0e7c4ca4915，sparse worktree `C:/x3p-wt-regatta-master`，46 文件。
- 做法：代码/资源取 df 版（先验这批文件 10-21 后 master 未改）；tsv 按提交逐笔 `x3_row_sync_branch.py`，再按 key 比「改到的行 == df 最终行」。
- ☠ row_sync 跳过 col0 为空的表头行：ActvGuildRegattaShip.tsv 加列后第3行（空注释行）tab 数没跟上 ⇒ 只能整文件取 df blob（前提 master 没改过该表）。判据=搬完 `git diff <df> -- <表>` 应为空。
- tableResInfo：master 已有远航赛条目，df 那笔顺带删的万圣 starship 三行不搬；宝箱道具图标 master 已移 New/（提审包修复），保留 master。
- MR !4350 → master 已建（can_be_merged，待 Maintainer 合；合后 master 自动排导表，核 FLOW=new）。worktree C:/x3p-wt-regatta-master 合后待清。
- 10-26 !4350 机审抓到真 BUG：UIActvGuildRegatta.prefab 第10361行 `m_PixelsPerU--- !u!1 &8812004471330019001`（10-22 c60f62b2e66 插 CaptainMark 时插在半行中间，原 Image 丢了 PixelsPerUnitMultiplier/BlendType 两行；10-22 记的「nitMultiplier: 1 残片」就是它，当时没修干净）。修=补两行+分隔符另起行；master 分支 b3e9c689abe（推到 !4350），df 直推 c8b7de021c8。☠YAML 插节点后必扫 `grep -n '.--- !u!'`（分隔符不在行首）+ 每个 `m_UseSpriteMesh` 后紧跟 PixelsPerUnitMultiplier。
- 10-26 开 Unity 体检（主仓原地、未切分支）：0 编译错；主仓工作区主界面 prefab 同步补了截断修复（=MR 版，未提交）。主仓与 MR 的差异只剩「公会内个人榜」在途批（proto/Center+Game Meta/RankReward.cs/Reward.prefab）。老问题：主界面 prefab 6 处 `m_TargetGraphic: {fileID: 698028356211485311}` 指向不存在对象（10-22 前 master 就有）⇒导入刷 Broken text PPtr、按钮无按压变色，待用户定修不修。Fx_WaterFlow RawImage 挂 Sprite 有重复加载提示。
- 10-26 公会内个人榜(!3856，10-21 已 closed)改提 master（用户「应该是推到master」）：在 !4350 分支 tip 上重做 commit 30844a46969 推回 !4350 分支（一个 MR 进 master，不叠 MR）；df 没有这批。worktree C:/x3p-wt-inguild（sparse+junction；协议生成要额外 sparse `TFWCore/Editor/ProtogenCore.cs`+`TFWCore/Script/`+`CSSharedHotfix/Common/Protos/`，`dotnet run --project server/Tools/ProtogenCli/ProtogenCli.csproj -- <client绝对路径>` 代替 make g；产物含 VersionControl.cs 的 MESSAGE_* 两行，要提交）。
  - 审查①迁移(决策)：Center OnStart→BackfillPersonalRanks（已进组未结算 personalRankId=0 的盟补建榜+NotifyStage 让各服回拉）；玩家侧个人榜改 SetTotalScore(本期累计功勋 data.score)幂等写，在加分/GuildRegattaOnUnionData(登录+镜像变更)时补齐。被否：Center 按旧组号榜迁分（Center 不知道玩家属于哪个盟）、联盟侧代离线成员写榜（UpdateRankScoreNtf 要玩家自身信息）。
  - 审查②「禁止改协议」=机审误报：仓内 `.agents/rules/shared/config-and-proto.md` 写明网络协议 proto 可手写、改后 make g 整目录提交；加字段对线上兼容，发布=服务端部署新版本重启（协议在主程序，不能只推 Hotfix）+客户端发 DLC（改动全在 Scripts/**，不用整包），两边同次上线；MESSAGE_VERSION 升号不挡老包（ENABLE_CHECK_MSG_VERSION 默认 false）。☠「整包」=客户端安装包，「部署」=服务端，别混说（10-26 用户纠正）。
- 10-26 14:05 !4350（含个人榜 30844a46969）重新机审 ✅无问题，can_be_merged，待 Maintainer 合；合后 master 自动导表，核 FLOW=new；服务端要部署重启、客户端发 DLC 即可（见上）。
- ✅ 10-26 14:18 !4350 已由 liyinghe 合入 master（merge 2663f2d6291，含 0e7c4ca/b3e9c68/30844a4）；master 导表 #1185 SUCCESS（FLOW=new，HEAD=2663f2d6291，合并自动排；jolt 手动触发回「任务不存在: excel」=没触发，不影响）。worktree C:/x3p-wt-regatta-master、C:/x3p-wt-inguild 待清（先列清单问用户）。

## 10-28 上线部署与分组
- 部署范围/分组规则/灰度决策/DLC 拉取率已归纳进 KB `00_交接文档.md` §6.5（唯一入口）。要点：iGame servers 内层列表=一个 Center 池；同 cfgId 时间重叠+服交集 Center 拒部署；建议全服一池+同期轻灰度（待用户拍板）。

- 🔴 11-04 用户改设计：**个人榜 = 整个分组（groupId）排名**，覆盖 10-16 的「公会内排名」（Center CreatePersonalRank 现为每公会一张）。邮件新专用模板 1000063（原 1000018 为 91 榜共用通用模板，不改）。个人榜奖励档按组内人数重核投放。执行 linkang-98，!5083 转 WIP 待功能改完。

- 🔴11-26 二期回归发现P0：联盟结算公会侧没落地(Center Settle done有，UnionActivityMeta.ApplyGuildRegattaSettle的`GuildRegatta settle union`两期0条/联盟榜邮件1000062领0/全部青铜)⇒升降段+联盟榜奖两期未发，待修+补发；首期正式池实例Center连Settle done都没有(未核)。证据+复跑=`KB\产出-数据分析\X3_公会远航赛_二期回归_20261126\README.md`（下期回归复制该目录改config/phase2.json+日期）
- 🔴11-26 根因定位：UnionActivityMeta 建条目 actvEndShowTime=endTime，只有 MainRankID∈ActivitySelfUnionRankTypes(catalog16) 才加展示期；109401 MainRankID=2094 是 catalog18 ⇒ endTime 当刻 RealRemoveActivity；Center OnActivityTimeEnd 同刻才 Settle→回拉→OnGuildRegattaMatchResult 时 GetActivityData=null 静默 return。本地 GM 立即结算在 endTime 前所以测不出。修法候选：93 型条目保留到展示期/结算不依赖条目；补偿=离线重算+GM联盟域设段位+批量补发

- 11-27 修复进度：!6269(公会侧远航赛条目保留到展示期结束=方案A，11-27 11:08 合master(88d8bab18d4)，未同步dev，待测试服验真实自然到期)、!6275(二期251盟青铜→白银逐盟GM工具，11-27合master(551e4a8d06b)，必须在下一期给公会建记录之前跑完)；缺口=两期联盟榜奖1000062补发+首期2盟段位，都不在任何MR里；发布=游戏服热更
- 11-27 合后待办（顺序）：①游戏服热更（先确认kadmin X3组织权限）②测试服开短期远航赛让它自然到期，禁用GM立即结算，验段位变化+settle union日志+公会榜邮件 ③热更后各服跑GM「[程序_数据修复]远航赛二期补段」apply=0预检→逐盟apply=1在现归属服写，见save_unconfirmed就停 ④master→dev同步MR ⑤待用户定：两期1000062公会榜奖补发、首期2盟段位
- 11-27 热更尝试：本机仍无 kadmin X3 权限（见 reference_x3_gold_hotfix_permission 11-27 段），修复已在 master 构建 409195(c6e60a38beef)，待有权限的人只热更游戏服或开权限后本机跑
- 11-27 热更进行中：批次 gold-1795762968，释放 34/34 成功，试水 GM 14968(3160,3190) 卡在 iGame 审批（linkang 账号无 GM 直接执行权限）；构建处于冻结状态；后续命令和凭据坑见 reference_x3_gold_hotfix_permission；证据目录 hotfix_20261127/
- 11-27 15:48 热更完成：全服 107/107 PASS(批次 gold-1795762968，构建409195 c6e60a38beef)，!6269/!6275 线上生效；构建已解冻；发布表第71行=成功；钉钉 errcode=0。剩：补段GM(251盟,下期部署前)/真实到期结算验证/master→dev同步/1000062补发+首期2盟
