---
name: reference_x3_actvgroupschedule_binding
description: X3 子活动要不要单独提 iGame 单的唯一判据——查 ActvGroupSchedule 有无绑定行；ActvGroupSchedule 管激活不只管 HUD 分组（推翻深海期间的错结论）
metadata: 
  node_type: memory
  type: reference
  originSessionId: 549921cb-db7d-4567-bdb3-e36bd4b4e0c7
  modified: 2026-08-06T11:52:06.769Z
---

X3 部署活动时判断**某个子活动要不要单独提 iGame 单**的唯一判据。2026-07-30 马戏节案用代码+配置双向证实，**推翻了深海期间记下的错结论**。

## 判据（开工前查这个，别凭印象）
查 `tsv/ActvOnline__ActvGroupSchedule.tsv` 有没有该子活动的行、且 `IsOn=1`：
- **有 → 不要单独提单**（宿主自动创建实例，窗口自动继承）。提了会**撞出两个实例**。
- **没有 → 必须单独提单**。

## ★「绑定开启」与「并进宿主界面」是两张表，别混（2026-09-09 周年庆每日豪礼实证）
问「这个子活动跟宿主挂上了吗」要分两层查，**绑了开启 ≠ 并进了界面**：

| 层 | 表 | 管什么 | 判据 |
|---|---|---|---|
| 生命周期 | `ActvOnline__ActvGroupSchedule.tsv` | 宿主开时自动创建子活动实例、窗口继承 | 有生效绑定行 = 不用单独提 iGame 单 |
| **UI 归属** | **`ActvOnline__ActvEmbeddedTask.tsv`** | 子活动**显示在宿主界面里**、可隐藏它自己的独立入口 | 有行 = 并进宿主面板；`HideChildEntry=1` = 活动列表里不再有它的图标 |

- 表结构：`ID / IsOn / HostActvID / ChildActvID / SortOrder / HideChildEntry`。
- 代码：`client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs`
  `GetEmbeddedTaskRelations(hostCfgId)` 按 HostActvID **遍历全表**匹配 ⇒ **一个宿主可挂多个子、一个子也可挂多个宿主**（罗盘四期共用一条每日豪礼就是这么配的）；
  `CheckIsHiddenEmbeddedTaskCfg(childCfgId)` 只要**任一行** HideChildEntry 命中就隐藏独立入口；
  红点由宿主承接（`CheckCanShowRedPoint` 带 `visitedActivityIds` 防环）。
  注释原话：「关系表只负责 UI 归属，**不改变宿主或子活动各自的开启、关闭与每日刷新生命周期**」。
- **配了还看不到？运行时有两道门**（`UIActvTaskTemplate.cs:102-125`，两条都 `continue` 跳过、不报错）：
  ① 旁挂子活动**必须已开启**（`CheckIsActivityOpen(embeddedActivityId) == Success`）——宿主开着但子活动没实例＝不显示；
  ② 子活动**必须有任务行数据**（`GetSubActivityData(...).Count > 0`）——任务表没配到它的 ContentID 就白挂。
  显示位置＝宿主任务列表**顶部**（`mSubActivityDatas.InsertRange(0, ...)`），领奖/日刷仍走子活动自己的逻辑。
- **「Unity 里没看到」先解 bytes 数条数**：`client/Assets/Res/Config/ProtoGen/ActvEmbeddedTask.bytes`，
  一条关系约 20 字节；`08 01 18 <host varint> 20 <child varint> 30 01` 就是一行。
  20 字节＝全表只有 1 条，别怀疑代码。改完还要走完「MR 合入 → jolt 导表 → 客户端仓拉到那份产物」三步才能在 Editor 看到。
- ☠ **实证漏配**：周年庆四条每日豪礼，GroupSchedule 四条都绑好了，`ActvEmbeddedTask` 却**只配了寻宝那一条**
  （表是 `37ef2633` 为它引入的，后加的三条忘了跟），另外三条一直是活动列表里的独立图标。
  ⇒ 换皮/加期时**两张表要一起复制**，见 [[project_x3_anniversary_blockA]] 台账 D61 补。

## 机制（代码锚点）
`server\GameServer.Hotfix\ServerActivityMeta\ServerActivityBasicMeta.cs` 的 `CreateGroupActivityIds()`（约 line 45-85）：
宿主 ServerActivity 启动时，按 `CActvGroupSchedule.Instance.ContentIndexIds[Master.CfgId]` 取出所有绑定行，逐个
`activityMgr.CreateNewServerActivity(actvCfgId, Master.OriginSeaArea, actvStartTime, actvEndTime, arkActivityId: Master.ArkActivityId)`。
- 时间：`actvStartTime = 宿主StartTime + cfg.StartTime`（StartTime 是**相对宿主的偏移**）；
  `DurationType=2` ⇒ `actvEndTime = 宿主EndTime`（同始终）；`=1` ⇒ `actvStartTime + cfg.DurationTime`
- 🔴**后加的绑定行对「已经在跑的宿主实例」不追溯**（2026-09-09 本地服 3080 实证）：
  `CreateGroupActivityIds()` 只在 `OnPostInit(isNew)` 即**宿主实例首次创建那一刻**跑一次。
  宿主实例已存在之后再往表里加绑定行，**不会补建子活动**，也不报错，就是静默地没有。
  - 实证：3080 上 102805(大富翁W2) 实例创建于服务器时间 9/8 11:58，当时 `10738`(→100621 罗盘累充W2) 已在配置里 ⇒ 带出来了；
    而 `10741`(→103904 每日豪礼) 是当天晚些才合入的 ⇒ **103904 一个实例都没有**，`printserveractivitybycfgid 103904` 报 1017012。
  - **判据**：发现「绑定行明明配了、子活动却没实例」，先比**宿主实例创建时间 vs 绑定行合入/导表时间**，别怀疑绑定写错。
  - **补救**：① 重新部署宿主（remove + deploy，会清宿主进度）② 或 GM 单独补开子活动
    `addserveractivitybycfgid <cfgId> <durationMinutes>`（TC=0 的活动**必须手动给时长**，
    不给会报 `cfg.TimeController not set for cfgId=..., please specify durationMinutes manually`）。
  - **线上同理**：给正在跑的期次补绑定行是补不进去的，只对**之后新开的期**生效。
- 🪤**分辨手上这份配置是哪条分支的**：qa 与 dev_festival 的绑定行号已分叉（罗盘 W2/W3/W4 在 df 是 `10738-10740`、在 qa 是 `10744-10746`）。
  解 `client/Assets/Res/Config/ProtoGen/ActvGroupSchedule.bytes` 搜行号 varint（`08`+varint(id)）就能判：
  有 10738 无 10744 ⇒ dev_festival；反之 ⇒ qa。
- **子活动继承宿主的 `OriginSeaArea` 和 `ArkActivityId`** ⇒ **宿主跨服，子活动也是跨服实例**
- 🔴**「宿主 IsGlobal 就不带子活动」是半句话，别照抄（2026-09-08 读码更正）**：`ServerActivityBasicMeta.CreateGroupActivityIds` 开头确实 `if (Master.IsGlobal) return;`，但那只是 **GameServer 侧让位**——跨服/全局宿主走的是 `server\CenterServer.Hotfix\CrossServerActivityMeta\CrossServerActivityBasicMeta.cs:243` 的**同名 `CreateGroupActivityIds()`**，逻辑一致（同样读 `ContentIndexIds` / 同样算 StartTime 偏移与 DurationType），只是改用 `CrossActivityModule.CreateNewServerActivity(..., ServerIds, relationActivityId: Master.ID, arkActivityId)` 按圈定服列表下发。⇒ **跨服主活动照样能带子活动，不必为了带子把它改回单服**。实证：周年庆 101030 弹弹乐（Type86 · CrossServerRank=1）正常带出 103905 每日充值任务 + 101039 专属累充。
- 表结构：`ID / IsOn / MainActvID(宿主) / 主活动(备注) / ActvID(子) / 活动名 / StartTime / DurationType / DurationTime`

## ★同一个子活动能不能挂多个宿主（复用同 ContentID）？判据=有没有玩家级累计进度 key
2026-09-08 周年庆罗盘线实证，两条一模一样的「随罗盘」子活动，结论相反：
- **累充型 100604（不能复用）**：进度走 `server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs:901`
  `AddTriggerData(EventTaskType.ActvRechargePointCount, contentId, price.Points)` ⇒ key=`(902, contentId)`
  **存玩家身上、Add 累加、跨期不重置**。四期共用一个 cid ⇒ W1 充到顶档的人 W2-W4 再开也推不动。
  ⇒ 必须**每期新建 ContentID**（= 新建进度 key = 每期从 0 起算）。周年庆做法见台账 D57（612/613/614）。
- **每日刷新型 103904（可以复用）**：「每日买任意礼包→领罗盘、次日刷新」**不累计**，没有 902 进度 key，
  ⇒ 同一个 cid 3904 直接加三条绑定行挂 W2/W3/W4 宿主即可（GS 10741/10742/10743），不必新建活动。
- 🪤 **复用前必须先把老那份的跨期窗口掐掉**：老绑定行若是 `DurationType=1` 固定时长跨到下一期，
  下一期宿主启动时 `CreateGroupActivityIds()` 会**再创建同 cfgId 实例** ⇒ 重复实例。
  正确姿势=老行一并改 `DurationType=2`（随宿主同窗）再加新行。

## 🪤 跨分支新增绑定行：编号前必须两边都查（撞号实证）
qa 与 dev_festival 双向分叉，各自往 GS 表尾追加时都会从同一个空号起编。
2026-09-08 实证：行号 `10738/10739/10740` 在 dev_festival 上是罗盘累充 W2/W3/W4（100621/622/623），
在 qa 上是推币机 106521/106522/106523 → 102255，**同号不同内容 ⇒ 将来合并是真冲突，禁批量选边**。
⇒ 新增绑定行前跑一遍两边号段：
`for br in origin/qa origin/dev_festival; do git show $br:tsv/ActvOnline__ActvGroupSchedule.tsv | cut -f1; done`
取**两边并集之后**的空号，别只看自己分支的 max+1。

## 为什么深海得出了相反结论（别再被它误导）
深海 memory 里曾记「ActvGroupSchedule 只管 HUD 分组不管激活，拼图 101828 必须单独提单」——**错的**。
真相：深海上线时 GroupSchedule 里那条绑定行（`10005`：102802 深海航行 → 101828 美人鱼的梦境）**还没配**
（行 ID 排在推币机 `10717` 之后＝后插入的），所以子活动没被自动带起，只能手动提单，于是把"当时的现象"记成了"机制"。
现在 10005 已存在且 IsOn=1，同样的活动**不再需要提单**。

## 已知绑定关系（2026-07-30 实查 origin/dev_festival）
| GS 行 | 宿主 | 子活动 | 时长继承 |
|---|---|---|---|
| 10005 | 102802 深海航行 | 101828 美人鱼的梦境（拼图） | Type2 同始终 |
| 10006 | 102803 马戏巡游（大富翁） | 101829 小丑的梦境（拼图） | Type2 同始终 |
| 10007 | 103101 马戏团寻宝（拓荒者之城） | 103102 寻宝门票特惠（门票阶梯） | Type2 同始终 |
| 10008 | 101027 马戏扭蛋机 | 101028 马戏庆功宴（积分） | Type2 同始终 |

⇒ 马戏节这三对（10006/10007/10008）**都不用单独提单**。其中 **101028 备注写的【本期不上线·勿部署】真意＝"不用你去部署"**，
它是扭蛋机的后台返利层（抽奖攒积分→到档回吐扭蛋币 1211，T1–T14 共 14 档），不出 UI，**IsOn=1 必须保留**（改 0 配置不导入、返利链直接断）。

## ⚠️ 区分两种"窗口跟随"
- **有绑定行** → 自动创建 + 自动继承窗口 ⇒ **不提单**
- **只是人为排了同一个窗口**（无绑定行）⇒ **照旧各自提单**。马戏节例：巡游 BP 102251 / 巡游集市 101344 窗口跟大富翁一致，但没有绑定行，**都要自己提**。

相关：[[project_x3_deepsea_festival]] · `KB\产出-数值设计\X3_马戏节\_马戏节_换皮清单与复用说明.md` · [[reference_x3_actvonline_serverlist_merged_gate]]

## ★上一层判据：这个活动到底需不需要 iGame 部署（2026-07-30 马戏节事故补充）
上面讲的是"子活动"，但**先要判活动本身属于哪一类**——判错会漏出线上事故（本案实证）：

| 类型 | 机制 | 要不要提 iGame 单 |
|---|---|---|
| **服务器活动** | 靠 iGame 建 ServerActivity 实例才激活 | **要** |
| **玩家活动（TC 驱动）** | 玩家登录时按 `TimeCycle` 窗口直接判开关（`ActivityMeta.cs:83-89` 登录批量兜底 → `CheckActivityTimeCycleIsOpen`:1461），**TC 窗口一开就全服可见** | **不要**，提了会开出**第二个重复实例**（两个页签/两份进度） |

- **判别**：看该 ActvType 是否落 `PlayerActivityIds`（`Tools/table_exporter/actvonline_def.py:516` 附近的分类）。**Type=18（拼图）就是玩家活动**。
- **★但玩家活动可以改造成 iGame 手动部署（2026-08-05/06 拼图 101831 实证）**：`TC=0` + 导表豁免（`PostProcessData.py` 的 `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS={<id>}`，按活动 ID 粒度放行，禁放开整个类型）+ 提 iGame 单驱动 ⇒ 窗口/圈服全归运营侧控制（W1 的集市/BP/签到本就是这么跑的）。**铁律=TC 与 iGame 单二选一**：TC 窗口开着又提单＝双实例（上表「不要提单」说的是 TC 驱动态，不是类型天生不能提单）。
- ⚠️**玩家活动的两个致命特性**：① **不受你排的 iGame 窗口控制**，只认 TC ② `Open/CloseServerList` 为空 ⇒ **开在全部服**，不受部署名单限制。
- ⚠️**别把 TC 当"占位"**：本案 `TC 1831` 备注写着"宽窗占位(实际开关靠iGame部署)"——**这句备注是错的**，它是真实激活器。`TriggerType=1 + StartTime 2026-07-01 + Duration 89d` ⇒ 7/1 起就是打开状态。
- **想改成纯部署驱动（TC=0）不一定可行**：导表会校验 `TimeController≠0`，除非该 ActvType 在 `SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE` 白名单或活动在 `ScheduleActvIDS` 里（`PostProcessData.py:1684/1817`）。Type=18 两者都不在 ⇒ 只能改 TC 窗口，不能置 0。

### ★占位 TC 必须填未来时间（本案真正的引爆点）
被导表校验逼着必须填 TC、但排期还没定时，**占位值一律填未来的远期时间**（如次年 01-01 起），绝不能填当前或过去的日期。同样是"占位"，两种写法的后果完全不同：
- 填未来 ⇒ 配置进发布分支+导表成功也不会开，等排期定了再收窄，安全。
- 填过去（本案填 `2026-07-01`，配的时候已是 7 月）⇒ **等于配了一个"立即生效"的开关**，只要配置进 master 并导表，当场全服打开。
配套两条：① **排期未定的活动，带激活器的配置别急着合进发布分支**（本案 07-28 合 master 时档期还没定，等于把雷埋进发布线，只等一次导表就炸）② **备注里写的"实际开关靠 iGame"这类断言不可信**，看到就去验该 ActvType 到底是玩家活动还是服务器活动——本案就是这句备注把后面所有人带偏。

### ★活动级别全貌表（判"要不要提单 / 能不能 GM 下 / 是不是跨服"的唯一依据）
定义在 `client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs`（**CSShared，服务端也用同一份**）。
`AllServerActivityTypes` 在静态构造函数里 `UnionWith` 四个集合拼出来（定义处是空 HashSet，**别只看定义处就下结论**）：

| 集合 | 成员（2026-07-30 实查） |
|---|---|
| `SeaAreaActivityTypes`(14) | SINGLE_STAGE_RANK · MULTI_STAGE_RANK · EXERCISE · UNION_SINGLE_RANK · CRAFTING · FISHING · VOYAGE · RANK_POWER_CAP · HERO_SECRET · HERO_SKILL_SELL · HERO_SKILL_TRY_OUT · DWARF · RED_PACK · WONDER_SCORE |
| `SingleServerActivityTypes`(8) | LUCKY_WHEEL · HERO_CHAMPION_ROAD · MECHA_WHEEL · COIN_PUSHER · **PIONEER_CITY(81)** · BP_FUND · **CIRCUS_GACHA(83)** · ALLIANCE_IPO |
| `SeaAreaUnionActivityTypes`(9) | UNION_SINGLE_RANK · BOUNTY · DONATE · TRANSPORT · UNION_TASK · KVK_MONUMENT · UNION_MERGE · SCORE_GUILD_INTERNAL · GVG |
| `CrossServerActivityTypes` | KVK · INVADE · CROSS_PREPARE · KVK_SEASON · **WISHING_POOL** · GVG · SLG_METEOR_WAR · BP_FUND |
| `CenterHostedSingleActivityTypes` | COIN_PUSHER · LUCKY_WHEEL（单服活动但走 Center 托管，为了复用跨服榜链路） |

**不在以上任何集合 ⇒ 玩家个人级**。实例：**`TRIGGER_TYPE_PUZZLE = 18` 四个集合全都不在** ⇒ 拼图是玩家个人级活动。

### ★玩家个人级活动关不掉：iGame 撤单无效、GM 也救不了（2026-07-30 实证）
| 手段 | 玩家个人级 | 服务器级 / 跨服级 |
|---|---|---|
| **iGame 撤单** | ❌ 无效（从没被 iGame 部署过，没有单可撤） | ✅ |
| **GM 下架** `GMRemoveServerActivityByCfgId` | ❌ 基本无效：注释原文「无服务端实体，只能对当前路由到的玩家删」⇒ 要 `!gm @<playerId> ...` **逐个玩家跑**；更致命的是**删完玩家一登录、TC 窗口还开着就立刻又回来** | ✅ 一条命令：服务器级广播 `OnSeaAreaActivityEnd`（在线即时清+客户端撤掉+离线登录兜底）；跨服级转发 Center 下推各服 |
| **改 TC 窗口 + 导表 + 热更** | ⚠️**改内容不生效**（TimeCycle 热更只处理 ID 差集，见下节）；改 TC **ID** 才生效，且只对新登录玩家 | ✅ |
| **改代码 `IsActivityBlockedOnServer` + 代码热更** | ✅✅ **唯一能立刻清掉所有人（含在线）** | ✅ |
代码锚点：`ActivityMeta.Gm.cs:20-39`（三级自动识别）+ `:45-63`（个人级只删当前玩家）。
- ⚠️**止损必须改在漏出的那个分支上**：本案 BINGO 从 master 漏（配置 7/28 进 master + master 导表 #2348 生效），改 dev_festival 对已漏出的完全无效。**先确认生产读哪个分支再动手。**
- ⇒ 排期原则：**玩家活动的窗口只能靠配置控制，没有运营侧应急阀门**。给它配 TC 要比服务器活动更保守（占位填未来时间），因为配错了没有 iGame 兜底。

### ★改 TC 止损的生效边界（2026-07-30 实战补充，比"改 TC 是唯一手段"更重要）
改 TC 能关掉玩家活动，但**不是立刻、不是对所有人**：

代码（`ActivityMeta.cs` 的 `OnPostInit` → `HandleNewPlayerActivityInfos`）：
```csharp
if (CheckActivityTimeCycleIsOpen(cfgId, now) != ErrCodeCommon.ErrCodeSuccess) {
    if (activityItem != null) RemoveActivity(activityId, cfgId, now: now);  // 判不过才删
    continue;
}
```
⇒ **只在玩家上线那一刻用最新 TC 重判**。所以：

| 玩家状态 | 热更后表现 |
|---|---|
| 从没进过 | ✅ 不再创建实例，看不到活动 |
| **当前在线** | ⚠️ **活动继续挂着**，要等他下线再上线才清 |
| 已下线 | ✅ 下次登录时实例被删 |

- **已创建实例的 start/end 是创建时固化的**：数仓 `activity_start_time/end_time` 改 TC 后仍显示旧窗口（本案仍是 7/1→9/29），因为改 TC 不去改实例字段，只会在登录时**整个删掉实例**。看到这个别以为热更失败。
- ⇒ **完全清干净要等一个自然登录轮换周期**（多数玩家一天内会重登）。想立刻全清只能 GM 逐玩家删——**且必须先把 TC 改过期再删**，否则删完立刻重建（TC 还开着）等于白删。这也是"TC 过期"和"GM 删"的正确顺序。
- ⚠️**热更链路是三步，缺一步都不生效**：① MR 合并 ② **master 导表(jolt) 产出新 bytes** ③ 配置热更下发到生产服。②没跑的话热更下发的还是旧 bytes。**"MR 合了"≠"改动上线了"**。

### ★★紧急下架活动的手段库（2026-07-30 实战挖到底，比上面那张表更完整）

#### 1. 为什么"改 TC 内容 + 热更"不生效 —— TimeCycle 热更只认 ID 差集
```csharp
// TimeCycleMeta.OnReload
if (!reloadTables.Contains("TimeCycle.bytes")) return;
var reloadCfgIDs = GetModule<TimeCycleMgr>().ReloadPlayerReloadCfgIDs;  // ← 差集
if (reloadCfgIDs.Count == 0) return;      // 同 ID 改内容 ⇒ 不进差集 ⇒ 整个跳过
InitPlayerCreateTimes(reloadCfgIDs); InitTimeCycleInfo(reloadCfgIDs);
```
⇒ **改已有 TC 行的 StartTime/Duration，配置热更后服务器仍用旧值**（本案实测：TC 1831 改完导表成功、热更后玩家重登活动照旧）。
`TimeCycleMgr` 定义在 HEngine 框架层，仓内只有调用处。

#### 2. ActvOnline 的 OnReload 是**全量**的（不受差集限制）
```csharp
// ActivityMeta.OnReload —— 每次配置热更都全量跑这三个
InitTriggerConditions();
RemoveBlockedActivities();          // IsActivityBlockedOnServer 命中 → RemoveActivity(force:true) + 通知客户端
HideInvisibleActivitiesOnClient();  // 仅前端隐藏，服务器数据不动
```

#### 3. `IsActivityBlockedOnServer` 是**硬编码 switch**，不是配置（`ActivityMeta.cs:1108`）
```csharp
switch (cfgId) {
    case 106003: return serverID is 1770 or 1780;
    case 101023: case 102234: case 105602: case 101825:
    case 10071801: case 101334: case 100594: return serverID is >= 1770 and <= 1790;
    case 106102: return serverID is 1880;
    default: return false; }
```
- 已有 8 个活动在用 ⇒ **是项目既定手段**。文件在 `GameServer.Hotfix` ⇒ **可代码热更**。
- 加一个 `case <cfgId>: return true;` + 代码热更 ⇒ **热更那一刻所有玩家（含在线）的实例被 force 删除 + 客户端界面即时撤掉**。

#### 4. 第四条路：`ReloadGameServer force=1` — 全量重载，绕过差集（最轻）
```csharp
[GMHandler("[程序_热更]ReloadGameServer", GMAuthorityType.GM_OP_SUPER)]   // GameServer/Modules/PlayPreloadModule.cs:91
private async ValueTask<...> GMReloadGameServer(string scriptMd5 = null, int force = 0)
    => await GameServer.Instance.Service.ReloadAllAsync(true, scriptMd5, force: force != 0);
```
`ReloadAllAsync` 是**整个 GameServer 的全量重载**（配置+脚本），不走 `TimeCycleMeta.OnReload` 的差集路径 ⇒ **配置已导表就位、只是没被加载时，跑一次 force=1 就能让新值生效，什么都不用改**。
- 权限 **`GM_OP_SUPER`**（高于普通 GM）。对线上有动作，**先在单服试**再推全服。
- 同类：`ReloadCenterServer` / `ReloadKvkServer` / `ReloadMapServer`。

#### 5. 改 TC 的正确姿势：**只加不删**
差集认的是「TimeCycle 表的 ID 变化」⇒ **新增一个 ID 就够，不必删旧行**：
保留旧 TC 行不动（变孤儿行，无害）→ 新建 TC 新ID = 目标窗口 → `ActvOnline.<活动>.TimeController` 指向新 ID。
- 差集识别到新增 ⇒ TimeCycleMeta 处理 ✅；ActvOnline 改动走全量 `InitTriggerConditions()` ⇒ 新指向立即生效 ✅
- **零删除** ⇒ 导表不可能因悬空引用失败，回滚只需把指向改回去。

#### 6. 「TC 行不存在」的安全性（三层，2026-07-30 查实）
| 层 | 后果 |
|---|---|
| **导表** | **硬校验**：`if not timeCycleData: raise ActvOnline配置错误...未能查找到相关TimeCycle配置`。同类校验在 Pack / PackWeek / ChainPack / FunctionUnlock / DateEvent / ActvOnline(单服+跨服+普通) 共 8 处 ⇒ **悬空引用进不了生产** |
| **玩家已有实例** | ✅ 不受影响 — 实例存**固化的 start/end 时间戳**，不存 TC 引用 |
| **登录重判** | 走 ActvOnline 指向的新 TC，行存在 ⇒ 正常判断，不会 null |
- ⚠️**删 TC 行 ≠ `IsOn=0`**：后者让 ActvOnline 整行不导入 ⇒ `CActvOnline.I(cfgId)` 返回 null ⇒ **服重启时 DeleteActivity 清实例丢数据**（铁律禁用）；删 TC 行只要同时改指向，ActvOnline 行还在、cfg 不为 null，**无此风险**。

#### ⇒ 紧急下架某活动的四条路（优先级：4 全量重载 > 5 只加不删换TC > 代码屏蔽 > 等重启）
| 方案 | 做法 | 生效范围 | 代价 |
|---|---|---|---|
| **代码屏蔽（最强）** | `IsActivityBlockedOnServer` 加 case + 代码热更 | **所有玩家含在线，立刻** | 改服务端代码 + MR + 代码热更 |
| 配置绕差集 | **删旧 TC 行 + 新建新 ID**，活动的 `TimeController` 指新 ID | 差集能识别 ⇒ 新登录玩家被清；**在线的仍要等重登** | 配置改动 + 导表 + 配置热更 |
| 等服重启 | 什么都不做 | 重启全量加载 ⇒ 已改的 TC 内容自然生效 | 零成本，但要等 |
- ⚠️**"改 TC 内容"这条单独用是无效的**（差集吃掉），只有配合"改 ID"或"等重启"才成立。

#### ⚠️ 选方案前先问：这个活动之后还要不要再开
三条路的"现在清得干净"和"以后重开要几步"是**反向的**，选错会多付两次热更：

| 方案 | 现在清得干净吗 | 以后重开要几步 | 玩家进度 |
|---|---|---|---|
| **代码屏蔽** | ✅ 所有人（含在线）立刻 | **2 步**：删 `case` + 代码热更；**且仍要新建 TC ID**（旧 TC 已过期、改内容无效） | **force 删除，进度清零** |
| **删旧 TC 行 + 建新 ID** | ⚠️ 新登录的清，在线的等重登 | **0 步**（新 TC 窗口到点自动开） | 同样清零（登录时 RemoveActivity） |
| 等重启 | 重启后生效 | 视 TC 窗口而定 | — |

⇒ **判据**：
- **之后不再开** ⇒ 代码屏蔽是终态，一步到位最省事。
- **之后还要开**（如挪到下一周期）⇒ **直接用「删旧 TC + 建新 ID，新 ID 窗口设成目标档期」**：一次配置改动同时办"现在关"和"到点自动开"，不用改代码、不用代码热更、也不用事后改回来。
- ⚠️ 两条路**都会清掉玩家已有进度**（`RemoveActivity(force:true)` / 登录重判时的 `RemoveActivity` 都是真删数据），且**未领奖励无兜底**（`GetUnclaimedPuzzleRewardIds` 无调用点）。已领到手的不受影响。

#### 7. ★占位 TC 的标准写法＝StartTime 填 2099-01-01（项目内既有正例）
排期未定但被导表逼着必须填 TC 时，**照抄这条**：
```
TC 1516（AO 100702 酒馆争霸）：TriggerType=1 · StartTime 2099-01-01 00:00:00 · Duration 6d23h59m59s
```
起始时间填 **2099-01-01** ⇒ 配置随便进发布分支、导表、热更，窗口永远轮不到，**不会自己开**；排期定了再把 StartTime 改成真实日期（注意：改内容受差集限制，见本文 §1，要么换 ID 要么全量 reload）。

**反例＝本案 TC 1831**：`StartTime 2026-07-01`（配的时候已经是 7 月了）+ `Duration 89d` ⇒ **等于配了个立即生效的开关**，配置一进 master 并导表就当场全服打开，漏出 26,658 玩家 / 121 服。
- 同一个项目里两种写法并存 ⇒ **不是不知道怎么写，是那次写岔了**。
- 2026-07-30 全表扫描（master）：`TriggerType=1 且当前窗口开着` 的活动 **0 个**（1831 已修），`窗口在未来` 的 1 个（就是 TC 1516）⇒ **2099 写法是项目内唯一在用的占位范式**。
- 扫描方法（以后排查同类雷可复用）：读 `TimeCycle` 取 `TriggerType=1` 的行，算 `StartTime + Duration` 区间，与当前时间比对，再 join `ActvOnline.TimeController` 找出对应活动；重点看「窗口已开 + 跨度异常大」的。

#### 8. ★IsOn=0 关活动：对玩家个人级同样有效，且能绕开差集（2026-07-30 查证）
`HandleExpirePlayerActivityInfos()`（`OnPostInit` 里跑，玩家上线触发）：遍历 `Data.activityDict`，`var cfg = CActvOnline.I(activity.cfgID);` **若 `cfg == null` 就进 removeIds**，收尾统一 `RemoveActivity(..., force: true)`。

⇒ **`IsOn=0` 改的是「配置行存不存在」而非「行内容」**：ActvOnline 的 bytes 里直接没这行 ⇒ `CActvOnline.I()` 必然 null ⇒ **完全绕开 TimeCycle 的差集机制**（这正是改 TC 失效、而 IsOn=0 能生效的原因）。玩家上线即 force 删实例、进度清零；想重开只需改回 1。

⚠️ **与「IsOn=0 铁律」的边界**（见 [[reference_x3_timecycle]]）：铁律禁用它，是因为**活动还要继续跑**时用 IsOn=0 会造成意外的数据清除（服务器活动重启时 DeleteActivity）。**若目的本来就是关掉活动、且接受进度清零，IsOn=0 是有效且可控的手段** —— 判据是「你是否还想让这个活动继续」。

### 事故复盘（教训在这）
马戏节 BINGO 拼图 `101830`：配置 07-28 进 master、master 导表 #2348 成功（07-30 16:44）⇒ **当天就对生产全量可见**。
数仓实测（`ods_user_activity`）：**26,658 玩家 · 121 个服**（超出计划部署的 118 服）· `ods_user_activity_result` 已有 **17 人领奖**（含计划外发出的鎏金魅影纪念卡）。
**根因链**：把 TC 当占位 → 以为靠 iGame 控窗口 → 排期写 W2(D7–D13) → 实际 TC 从 7/1 就开 → 配置一进 master 并导表就漏。
**⇒ 排期前必须先判活动类型**：玩家活动的窗口＝TC 窗口，配置进发布分支+导表成功那一刻就生效，**没有"提单前不会开"这回事**。

## 「要不要提 iGame 单」是三分法，不是二分法（2026-08-24 周年庆大富翁族实证）

原判据「有绑定行=不提单」漏了第三种：**TC 即开关**。完整三分：

| 情形 | 开关是什么 | 提单？ |
|---|---|---|
| 有 `ActvGroupSchedule` 绑定行 | 宿主活动（`StartTime` 相对宿主开启、`DurationType` 决定跟不跟宿主结束） | **不提** |
| TC 填了真 TimeCycle（绝对起点+时长的宽窗） | **TimeCycle 本身**——改窗口就是改排期 | **不提** |
| TC=0 且无绑定行（靠 ActvType 豁免过导表） | iGame 部署 | **提单** |
先例：马戏 BINGO 拼图 `101830` 的 TC `1831` 备注原文写着「**TC即开关·勿提iGame单;W2要开需重设窗口**」。

**周年庆大富翁族的实际落法（12 个活动 → 只提 6 单）**：
- 大富翁 ×4（102805/06/07/09，ActvType 28 豁免、无绑定）→ **各 1 单**
- 巡游BP ×2（102257/102258，ActvType 22 豁免、无绑定）→ **各 1 单**
- 巡游集市 ×4（101348-101351）→ 绑各期 voyage，`DurationType=2` 随宿主结束 → **0 单**
- 拼图 ×2（101833/101834）→ TC 1833/1834 宽窗即开关 → **0 单**

⚠️ **一个容易搞反的因果**：集市和 BP 的 TC 能填 0，是因为 ActvType(13/22) 在
`SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE` 豁免名单里，**不是因为有没有绑定行**。
绑定行只是豁免路径之一（见 [[reference_x3_timecycle]] 末节的四条件）。
判"提不提单"看的是**谁控制开关**，判"TC 能不能填 0"看的是**豁免条件**，两件事别混。

## 2026-08-26 周年庆实查：绑定关系与马戏**不同形态**，提单口径跟着变

`origin/dev_festival` 上周年共 **7 条绑定行**（全部 `IsOn=1 / 偏移0 / DurationType=2 同始终`，格式与马戏三条一致）：

| GS 行 | 宿主 | 子活动 | 与马戏同模块比 |
|---|---|---|---|
| 10721 | 102806 航海之路-凌霜 | 101348 巡游集市-W1 | 🆕 **马戏没挂** |
| 10722 | 102805 航海之路-赛米拉 | 101349 巡游集市-W2 | 🆕 同上 |
| 10723 | 102807 航海之路-柳柳 | 101350 巡游集市-W3 | 🆕 同上 |
| 10724 | 102809 大富翁W4(海盗) | 101351 巡游集市-W4 | 🆕 同上 |
| 10725 | 103103 周年寻宝 | 103104 门票阶梯礼包 | 与马戏 10007 一致 |
| 10726 | 101033 扭蛋机W2 | 101034 扭蛋积分W2 | 与马戏 10008 一致 |
| 10727 | 101035 扭蛋机W4 | 101036 扭蛋积分W4 | 同上 |

### ⚠️ 提单口径的差异（照马戏的印象提会撞实例）
- **巡游集市 4 个（101348-101351）：周年有绑定行 ⇒ 不要提单**。
  马戏那边（101344）**没有**绑定行、要自己提 —— 印象里"集市要提单"在周年**不成立**。
  这是升级：周年只提大富翁 4 张，集市自动创建 + 窗口自动继承。
- **拼图（101833/101834）：周年没挂 ⇒ 要提单**。
  而马戏拼图（101829）**有**绑定行不用提 —— 这一项两边正好**相反**。
- 巡游通行证 102257/102258 两边都没挂 ⇒ 都要提单。

⇒ 教训重申：**每期都要现查 GroupSchedule，禁止拿上一期的印象套**。同一个模块两期可以完全相反。

## ★ `ActvOnline.c7 (TimeCycle) = 0` 的含义：无 TC、只能手动上
`TimeCycle__TimeCycle.tsv` 里**不存在 id=0**，所以 c7=0 就是"不由 TimeCycle 驱动"（全表 151 个活动都是 0，是主流）。
⇒ 看到 c7=0 **不要当成配置漏填**。周年上游有一条提交就叫「周年活动统一TC0并补合服屏蔽」，是有意为之。
另一种"挂了 TC 但永不自动开"的写法：TC 的开始时间写 `2099-01-01` 或 `9999d`（占位窗口，实际靠手动/特殊服时间控制）。
⇒ 判「会不会自动开」要同时看 **c7 是否为 0** 和 **GroupSchedule 有无绑定行**，后者才是"宿主一开就跟着开"的来源。

## ★★ 绑定子活动在测试服会**累积孤儿实体** —— 排查"活动重复"必读（2026-08-26 实证）

### 现象
实机看到"集市/拼图/通行证各出现 2 个"。逐层查完真相是**三种不同原因**，别混为一谈。

### 原因一：名字太像，其实是两套节日并存（最常见，不是 BUG）
GM 同时开了马戏和周年，两边同模块的界面名只差一个字：
| 模块 | 马戏 | 周年 |
|---|---|---|
| 集市 | 101344 **巡游**珍宝集市 | 101348 **巡航**珍宝集市 |
| 通行证 | 102251 **巡游**通行证 | 102257 **巡航**通行证 |
| 拼图 | 101829 美人鱼的梦境 / 101830 马戏拼图 | 101833 星海拼图 |
⇒ **先按 cfgId 核对是不是同一个活动**，再谈重复。本次拼图/通行证的"重复"全是这一类。

### 原因二：宿主自动创建 + 又手动开了一次 = 真双实例
绑定行让宿主 `CreateNewServerActivity` 子活动（`ServerActivityBasicMeta.cs:CreateGroupActivityIds`）。
若此前已手动 GM 开过同一个 cfgId，就变成 2 个。日志特征很好认：
**子活动的 activityId = 宿主 activityId + 1**（同批雪花号），时间戳同一秒。
⇒ 有绑定行的子活动**绝不能再手动开**（这也是"有绑定行不提单"的真正原因）。

### 原因三：孤儿实体累积（测试服特有，最坑）
**36 条绑定行里 31 条的子活动 ActvType 都是「个人级」**（不在 `AllServerActivityTypes`
= SeaArea{6,7,8,12,15,17,28,35,43,47,51,52,59,67} + SingleServer{10,55,60,65,66,81,82,83,84,86}
+ Cross{19,20,24,30,50,53,68,82}）。常见的 13 兑换 / 18 拼图 / 22 通行证 / 63 阶梯礼包 **全是个人级**。
这是**正常形态**（尼罗/深海/马戏/入侵/KVK 现役全都这样），不是配置缺陷。

但由此产生一个测试服陷阱 —— 两个 GM 走的是**不同层**：
| GM | 作用层 |
|---|---|
| `RemoveServerActivityByCfgId` | 个人级 ⇒ 走 `RemovePlayerLocalActivityByCfgId`，**只删玩家身上那份** |
| `PrintServerActivityByCfgId` | 读 `ActivityMgr.mCid2Ids`，**只看服务端实体**（反射拿私有字段） |

⇒ 后果链（本次实测）：
1. 手动开 1 个 + 宿主带 1 个 = 实体 2 个
2. `Remove` 报 `removed 2 player activities` —— **玩家层清了，实体一个没删**
3. 撤宿主再重开 ⇒ 宿主又带 1 个 ⇒ **实体 3 个**，且重开时会把实体全同步回玩家身上
4. 再 `Remove` 报 `removed 3` —— 玩家层又清空，实体仍是 3
5. **撤宿主不会连带清子活动实体**（宿主的 `groupRelatedCfgIds` 随宿主一起消失，实体成孤儿）

⇒ **孤儿实体没有任何 GM 能删**（个人级不走实体路径、Print 只读）。
   影响面：玩家层清空后**界面不会重复**，但每次重开宿主都会再叠一个孤儿。
   **要真正归零只能重启服务端**（实体在 EntityModule 内存里，`mCid2Ids` 只是索引）。

### 排查顺序（照这个走，别一上来就怀疑配置）
1. 界面上两个东西的 **cfgId 是否相同** → 不同 = 两套节日并存，收工
2. `PrintServerActivityByCfgId <cfgId>` 看实体数
3. 聚合日志里的 `UpdateActivityStateNtf`，按 `cfgID` 数**不同的 activityId** = 玩家实际持有数
   （⚠️ 字段名是 `cfgID` 大写 D；最后一条 Ntf 通常是增量只含 1 条，必须全量聚合）
4. 实体多而玩家层为 1 ⇒ 孤儿残留，**界面无碍**，要清就重启服务端


## ★ 「第几周开什么」不在 gdconfig 里（2026-08-26 周年庆拼四周排期实证）
被问「把第一周排期列一下」时，别去翻排期表 —— **没有那张表**：
- `ActvOnline__ActvGroupSchedule` 只管**主活动下挂哪些子活动**（周年全套 37 个活动里只有 4 条绑定：
  各期大富翁挂对应巡游集市、寻宝挂门票阶梯、扭蛋机W2/W4 各挂庆功积分），**不是周次表**。
- 节日活动统一 `ActvOnline.TimeController=0`，**真实排期由 iGame 部署控制**（甘特图在 GSheet，走 `igame-actv` skill）。
⇒ **周次的唯一可读来源＝`ActvOnline` 备注列(col2) 里的 `W1/W2/W3/W4` 标记** + 案子台账。
范式产物：`KB\产出-数值设计\X3_周年庆\_块A_ID台账与决策记录.md` §「四周排期全表」（37 个活动按周分好）。

## ☠ 按单一关键词筛活动清单会漏主模块（同日实踩）
周年 37 个活动里，34 个备注是「**26周年庆**-xxx」，但 `102805/102806/102807`
（大富翁 W1/W2/W3，**三个主模块**）写的是「**周年庆**航海之路-凌霜」⇒ `grep 26周年` 直接漏掉它们。
**判据：筛出来的条数必须跟另一个口径对账**（本案用 `ActvType` + ContentID 段位交叉验，
11+6+12+8=37 与总数对齐才收工）。只要"我筛了一次就当全了"，就会交出缺主模块的清单。

## ★「某个子活动要屏蔽/不让它露出来」——先判是四条链里的哪一条（2026-09-01 周年庆功宴实证）
清空 GroupId **不等于**不出现。四条独立显示/激活链，各管一段，屏蔽前要对号：

| 链 | 管什么 | 关它的做法 |
|---|---|---|
| `ActvOnline.GroupId`(idx38) | 节日 hub 面板里的入口 + 批量部署会不会带上 | 清空 |
| **`ActvGroupSchedule` 绑定行** | **宿主一开，子活动自动创建实例**（绕过 GroupId！） | 该行 IsOn 改 0 |
| **客户端 `ActivityConst.DataSourceOnlyHostActvTypes` / `DataSourceOnlyActivityCfgIds`** | **活动集合面板(UIActvMainPanel)里的独立入口** | 挂宿主类型（首选）或登记 cfgID |
| `ActvOnline.Calendar`(idx29) | 日历那条显示链路 | 配 0 |

**马戏庆功宴 101028 的「特殊处理」= 第1条(清 GroupId) + 第3条(客户端登记名单)**，绑定行 10008 一直是 IsOn=1
—— 也就是活动照常随扭蛋机开、积分照常攒，只是不露独立入口，玩家从扭蛋机界面底部轨道领。
周年克隆 101034/101036 只带了第1、4条，**第3条漏了 ⇒ 酒馆活动面板露出独立入口**（已修，见
[[project_x3_anniversary_blockA]] §D30 与换皮清单 `must-check.md` §三.5）。

☠ **`CActvGroupScheduleCfg` 生成类没有 `IsOn` 属性** —— 导表阶段就把 IsOn=0 的整行过滤掉了
（tsv 表头注释「所有表的 IsOn 用法应相同」）。写客户端/服务端代码遍历绑定行时**别引用 `.IsOn`，编译不过**；
配置里能读到的行本身就都是开启的。

☠ **`ContentIndexIds` 只有「宿主→绑定行」正向索引，没有反向**。要按子活动反查宿主只能遍历 `Instance.Configs`
（全表数十行，量级可忽略）。别为此建静态缓存 —— 热更 `ReloadGameServer` 重载配置后会取到旧值。

## 怎么「加」一条绑定行（2026-09-01 周年四期拼图挂大富翁实操）

前面讲的是「查有没有绑定行 ⇒ 要不要提单」。这段是反过来：**主动加绑定行，把该提的单省掉**。

### 表结构（`tsv/ActvOnline__ActvGroupSchedule.tsv`，9 列）

| 格位 | 字段 | 说明 |
|---|---|---|
| `[0]` | 编号 | 本表自己的 ID |
| `[1]` | IsOn | 1=开启（0/空=不导出该行） |
| `[2]` | **MainActvID** | 主活动 ActvOnline ID |
| `[3]` | 主活动（备注） | 只是给人看的 |
| `[4]` | **ActvID** | 子活动 ActvOnline ID |
| `[5]` | 活动名（备注） | 只是给人看的 |
| `[6]` | 开启时间 | `0`=跟主活动同时开；也可填 `4d`=主活动开启 4 天后开 |
| `[7]` | 持续时长类型 | `1`=填持续时长（配 `[8]`）；**`2`=随主活动结束而结束**（最常用） |
| `[8]` | 持续时长 | `[7]=1` 时才填，如 `10d` |

**先例照抄对象**：`10010` = `102808` 尼罗航行 → `101832` 尼罗秘境拼图，`0` / `2`。
（同族：`10009` 尼罗珍宝集市、`10011` 尼罗航海通行证；`10728` 是带延迟的例子 = 主活动开 `4d` 后开罗盘累充、持续 `10d`。）

### 落地姿势
用 `tsv_edit.py clonerow` **克隆同主活动的已有绑定行**，只改 `[4]`/`[5]` —— 免得手拼行漏列（本表 9 列，列数不一致会 gate mismatch）：
```
clonerow --file tsv/ActvOnline__ActvGroupSchedule.tsv --from 10721 --new-id 10730 --after 10721 \
         --set "4=101833" --set "5=巡游拼图-W1 凌霜"
```
新编号先跨分支查空闲（dev / dev_festival / master / qa 都要），diff 应为纯 `N 0`。

### ☠ 配对坑：主活动 ID **不按期次顺序排**
周年庆四条大富翁：**W1=`102806` / W2=`102805` / W3=`102807` / W4=`102809`** —— 按 ID 大小顺推会把 W1/W2 配反。
**一律按角色名/期次备注逐条核**（凌霜=W1、赛米拉=W2、柳柳=W3、海盗=W4），别按号顺推。
偷懒办法：克隆**同一主活动已有的那条**绑定行（如集市行），主活动列天然是对的，只改子活动列。

### 🔴 加完绑定 = 禁止再提该子活动的 iGame 单
绑定 + 提单 **会重复开活动**（见 [[reference_x3_server_activity_duplicate]]）。
加绑定这件事必须同时更新排期/待办里的「待提单」清单，否则下一个人照着旧清单提了就是事故。

### 附带结论
- 子活动 `TimeCycle=0` + 有绑定行 = 正常组合（开关由主活动给）。导表的 TC≠0 校验对
  `ScheduleActvIDSSet` 里的活动豁免，所以**加了绑定就不必再往 `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS` 里加 ID**。
- 周年拼图原本 **既无绑定行、TC 又是 0** ⇒ 谁都不会开它。这种「双零」状态是静默漏配，
  配置表上看不出错、导表也不报错（因为 ID 在豁免白名单里），只有实机不出现。**巡检节日时把「双零」当红旗扫一遍。**

## 两个补充事实（2026-09-01 每日充值任务挂载实证）

**① 豁免集合的确切来源 = 本表的「子活动列」**
`PostProcessData.py:1712`：`ScheduleActvIDS = getTableRowDataByPrimaryKey("ActvGroupSchedule","ActvIDS").ActvIDS`；
校验处在 `:1833` 判 `item.ID not in ScheduleActvIDSSet`。
⇒ **凡在本表当过子活动的活动，`TimeCycle=0` 自动豁免**，不必再往 `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS` 加 ID。
反之 TC=0 且**无**绑定行的活动必须加白名单，否则导表报 `活动ID:X 时间控制器ID:0 不能是0` FAILURE。

**② 「累充（ActvType=5）当主活动」全表零先例 —— 别赌**
40+ 条绑定行的主活动全是**容器型**：大富翁/航海之路、世界入侵、风暴逐鹿、大转盘、推币机、寻宝、扭蛋机、弹弹乐、酒馆。
累充 / BP / 周卡这类**自身就是子模块**的活动，只出现在子活动列。
⇒ 想把某活动"挂到某条累充上"时的正确做法：**看那条累充自己挂在谁下面，挂到同一个主活动上**
（实例：罗盘累充 `100604` 绑在大富翁 `102806` 的 `4d`/`10d` 上 ⇒ 它的每日充值任务也绑 `102806`、抄同样参数）。
若那条累充**没有**容器主活动（如周年累充 `100601` 是 iGame 直接部署），**别硬造绑定** ——
沿用 iGame 部署 + 加导表白名单，代价只是一张单。

## ☠ `ActvOnline__ActvGroupSchedule.tsv` 第2列是 `IsOn`，**填 0/留空的行根本不导出**（2026-09-03 实证）

表头注释原文：`0/填空=不导出该行数据 / 1=开启 / 2=随主活动结束而结束`。
⇒ **「表里有绑定行」≠「绑定生效」**。判「这个子活动要不要提单」时，除了看有没有行，
   **必须同时看第2列 IsOn**；`IsOn=0` 的绑定行等于没绑定，照样得提单/照样会漏配。

**实例**：qa 上 43 条数据行里有 3 条是关的（ID 10201 / 10301 / 10302，09-01 提交
「anniv 每日充值任务补挂另外三条累充(qa) + 清罗盘残留」关掉的），所以导出的
`ActvGroupSchedule.bytes` 只有 40 行的量。

**连带的一个假信号**：本地导表产物比 x3-project 仓库里 robot 回写的那份 **小**（1280B vs 1313B），
第一反应是「我导错了/我的是旧的」——其实是 **robot 那份早于关行提交**，我的才是新的。
⇒ 比对 bytes 大小对不上时，先查这张表有没有「行被关掉」，别急着回退自己的产物。

关联 [[reference_x3_actvgroupschedule_binding]] [[reference_x3_local_server_truth]]

## 实配纠正：周年巡游拼图 101833 **是绑在大富翁 102806 上的**（2026-09-03 实机实证）

排期总览 HTML 写的是「巡游拼图① 101833 …**要提单** · ⚠️马戏是绑定的，周年没绑」——**实配不是这样**。
本地 GM 只开 102806，日志同一毫秒连出三条：
```
CreateNewServerActivity: cfgId: 102806 …
CreateNewServerActivity: cfgId: 101348 …   ← 巡游集市 W1
CreateNewServerActivity: cfgId: 101833 …   ← 巡游拼图①
```
随后单独开 101833 被拒 `already existed`。⇒ **101348 和 101833 都随 102806 自动开，两个都不用提单。**

⇒ 通用教训：**台账/策划案里的「要不要提单」是开工那天的结论，会过期**；
   判据永远是现查 `ActvOnline__ActvGroupSchedule.tsv`（还要看 `IsOn`），
   或者干脆在本地开一次主活动，看日志连带出来几条——**实机连带 = 最硬的绑定证据**。

## ★ `DurationType` 决定「绑定子活动会不会随宿主一起出来」（2026-09-03 本地实证）

`ActvOnline__ActvGroupSchedule.tsv` 列序：`[0]ID [1]IsOn [2]MainActvID [3]主活动名 [4]ActvID [5]活动名 [6]StartTime [7]DurationType`。

- **`DurationType=2`（随主活动结束）→ 宿主一开，子活动同一毫秒被带出来**，`DurationTime` 必须为 0。
- **`DurationType=1`（固定时长）→ 宿主开了它也不出来**，它有自己的起始/时长，到点才开；`DurationTime` 不能为 0。
  （导表器 `actvgroupschedule_def.py` 就是这么校验的。）

实例：102806 周年大富翁下挂 4 条绑定 —— 10721→101348 巡游集市(型2)、10730→101833 巡游拼图(型2) **开主活动时立刻带出**；
10734→103904 每日豪礼-罗盘(型1)、10728→100604 罗盘累充(型1) **没出来**，与排期「罗盘累充 D4=09-08 起 10 天」一致。

⇒ **别把「型1 的子活动没出来」当成漏配**，先看 DurationType；要在本地提前测型1 的线，手动 GM 开它即可。

---

## ★2026-09-21 本地服 3080 实测：一张主活动单到底开出几个实例（周年庆第二轮核单时验的）

问「提一张单会触发几个活动」别再数绑定表行数——**海域型活动会按海域倍增**，实测取证如下。

### 实测：`GMDeployServerActivity 102806`（大富翁W1，ActvType=28）→ **19 个实例**

| 层 | 数量 | 说明 |
|---|---|---|
| 主活动 `102806` | ×1 | |
| fan-out 子活动 | ×4 | `101348` 巡游集市W1 · `101833` 巡游拼图W1 · `103904` 每日豪礼-罗盘 · `100604` 罗盘累充 |
| 小计/海域 | **5** | |
| 海域数（3080 当前） | **×4** | `originSeaArea` = 1 / 2 / 4 / 8 |
| **合计** | **20 − 1 = 19** | 海域 4 的 `103904` 被并存闸 skip，见下 |

⇒ **ActvType 28 命中 `ActivityConst.SeaAreaActivityTypes`**，`GMDeployServerActivity` 与 ark 部署路径都会
`foreach (originSeaArea in GetMapMergeOriginSeaAreas())` 各建一套（`ActivityMgr.Ark.cs:176` / `:413`）。
**算「触发数量」＝ (1 + 绑定子活动数) × 该服海域数**，不是绑定表行数。

### 并存闸（2026-09-11 `4ddffc656e7` zhangli「ark 部署入口 + 活动组 fan-out 双闸」）实证生效
日志原文：
```
CreateGroupActivityIds skip duplicated sub activity: mainCfgId 102806 mainActivityId ... subCfgId 103904 ... conflicts with existing activityId ...
```
- fan-out 侧闸＝`ServerActivityBasicMeta.CreateGroupActivityIds` 里 `FindOverlappingActivity(子cfgId, Master.OriginSeaArea, ...)`，命中只跳这一个子活动，不影响主活动和同组其它子。
- ark 侧闸＝`ActivityMgr.Ark.cs:164` `FindOverlappingActivity(cfgId, ANY_SEA_AREA, ...)` → `ErrCodeActivityDuplicateDeploy`(**1017250**)，
  **任一海域已有同 cfgId 重叠实例就整次拒掉**。
⇒ 就算误提了有绑定行的子活动，现在也不会再重复开（09-11 前会，周年庆 W1 就因此擦了 192 条 GM 单）。**但仍然别提**——提了必被拒，白占一张单。

### ☠ 删主活动**不会**删子活动（本次副产物实证）
`GMForceRemoveServerActivity <主活动id>` 删掉 `102807` 后，它 fan-out 出来的 `103904`/`100622`/`101350`/`101834`
**全部留在服上成为孤儿**——正是它们让后来 102806 在海域 4 的 `103904` 被 skip。
⇒ 生产上**撤单/重提前要单独清子活动**，否则重提时子活动会被并存闸静默跳过，宿主开了、子活动却挂在旧窗口上。

### 🔴 `1017011` 的真身（纠正旧结论）
`ErrCodeActivityCreateFailedServerNotSupported = 1017011` @ `client/Assets/Scripts/CSShared/Common/ErrCode/ErrCode.Activity.cs:66`，
**就在 x3-project 本仓，不是 ark 平台侧的码**（[[project_x3_anniversary_blockA]] 里那句"搜不到"已改）。
它＝游戏服 `CreateNewServerActivity` 返回 null，**头号成因是 `BaseActvID` 互斥**
（`ActivityMgr.cs:1167` `CreateNewServerActivity: cfgId {0} blocked by BaseActvID mutex`）。
⇒ 提单 status=14「部署失败」且 deployMsg=1017011 时，**先查同 BaseActvID 的上一期是不是还开着**，别只会原样重提。

### 本地服验这类事的正确姿势（telnet 回包拿不到时）
3080 的 `TelnetModule.OnClientConnectedAsync` 会抛异常、**GM 结果不回显**，`x3_gm.py` 只能看到 echo。
**改用日志取证**（`server/GameServer/bin/Debug/net8.0/logs/game-3080.<日期>.log`）：
- 发命令前 `wc -l` 记行号，发完 `sed -n '<行号>,$p'` 只看增量；
- 关键 grep：`CreateNewServerActivity: activityId: ` / `skip duplicated` / `blocked by BaseActvID` / `Delete activity`；
- `PrintServerActivityByCfgId` 的结果也在日志里（`cfgId=X, count=N` + 逐条 `id:... start:... end:...`）。
- ⚠️ `x3_gm.py` 多命令时 `--wait` 别给大值（5 条 ×20s 会超 120s 被切到后台且不落盘）；**批量删实例用 `--wait 1.5`，一次 7~12 条稳过**。

## ★同 BaseActvID 能不能「同时提两张、时间错开」＝ 能（2026-09-21 读码，行为在 09-10 改过）

问「W1 和 W2 的大富翁能不能一次全提」「同一个 cfg 提两张不同窗口的单行不行」，判据**只看窗口重不重叠**。

### 判据（两道闸逐字相同）
```csharp
if (startTime >= activity.EndTime || activity.StartTime >= endTime) continue;   // 不重叠 → 放行
```
半开区间 `[start, end)`，**首尾相接不算冲突**（上一期 23:59:59 结束、下一期 00:00:00 开始 → 放行）。

| 场景 | 走哪道闸 | 位置 | 拒绝码 |
|---|---|---|---|
| 同 `BaseActvID`、**不同** cfg（102806 W1 / 102805 W2） | `IsServerActivityBaseActvMutexBlocked` | `GameServer/Modules/ActivityMgr.cs:977` | `1017011` `ErrCodeActivityCreateFailedServerNotSupported` |
| **同一个** cfgId 两张单 | `FindOverlappingActivity` | `GameServer/Modules/ActivityMgr.Ark.cs:246` | `1017250` `ErrCodeActivityDuplicateDeploy` |

### 🔑 这是修过的行为，别拿老经验答
`7fab5891a9c`（2026-09-10 zhangli「服务器活动互斥改按档期区间判重叠」）。代码注释原话：
> 按半开区间判重叠，首尾相接不算互斥，**因此提前给同基准活动排非重叠的后续档期不会被拦**
> （**旧实现按提单时刻 now 判活跃，导致未来档期一律建不出来**）。

已确认 `7fab5891a9c` 与双闸 `4ddffc656e7` **都在 `origin/master` + `origin/dev_festival`**（`git branch -r --contains`）。
时间线吻合：09-10 正是提 W2 大富翁 `102805` 那天，`102806` 还在跑（09-07~09-13），踩到旧逻辑当天改的。

### 三个额外放行/收紧条件（`FindOverlappingActivity` 独有）
- **放行**：同 `arkActivityId`（同一次部署的重试与海域 fan-out，保幂等）；`ArkActivityStatus == ARK_ACTIVITY_STATUS_CLOSED`（运营已下线的允许重开）；合服迁入实例（`ServerId != Config.ServerID`）。
- **收紧**：ark/iGame 部署入口传 `ANY_SEA_AREA(-1)` ⇒ **任一海域已有重叠实例就整次拒掉**，不是只拒那个海域。
- ☠ **`originSeaArea=0` 视为「全服可见」，与任何海域都相交**。所以「运营手开一份(拿 0) + 主活动 fan-out 带一份(拿具体海域号)」是**真冲突**——这正是有绑定行的子活动不能单独提的底层原因。

### 落地结论
同一节日的多期活动**可以一次性全部提完**，不必等上一期结束再提下一期，只要窗口不重叠。
考虑到审批要排队（林康号提单停 `status=2` 待审，历史约 2.5h），一次提完反而更稳。

## 2026-09-22 · 提单前必查的两半判据（挖孔线实摔，两条都栽过）

### ① 备注写「绑定XXX」≠ 真有绑定行 —— 判绑定只认 `ActvGroupSchedule`，不认备注列
挖孔线 `101040`（海底探秘累充）和 `102270`（海底探秘通行证）的备注都明明白白写着
「**绑定108501**」，但 `ActvOnline__ActvGroupSchedule.tsv` 全表只有 `103906` 一条
（行 `10751`，`StartTime=0 / DurationType=2`）。
⇒ 照备注理解就会漏提这两张单，挖孔的累充和通行证**根本开不出来**。

这条坑有**两个反向**，所以两边都要查同一张表：

| 方向 | 症状 | 后果 |
|---|---|---|
| 有绑定行却单独提了 | 周年庆 `100604`/`103904` | **双实例**，事后擦了 192 条 `forceremoveserveractivity` |
| 备注说绑定其实没绑、于是没提 | 挖孔 `101040`/`102270` | **该开的没开** |

⇒ **唯一判据**：`grep` 一下 `ActvGroupSchedule` 里有没有 `IsOn=1` 且子活动=该 cfg 的行。
备注列只是策划留给自己看的，不参与任何逻辑。

### ② 跨服判据是**两半**，只看 ActvType 集合会漏
    ActivityUtils.IsCrossActivity = cfg.CrossServerRank  ||  ActvType ∈ CrossServerActivityTypes
**任一成立即跨服。**
实摔：`108501` 挖孔异星探索 `ActvType=85`，85 不在 Cross 集合 `{19,20,24,30,50,53,68,82,90}` 里，
我据此判成「不跨服」并写进了清单——但它 `CrossServerRank=1` / `RankID=2085`，**是跨服活动**，
单服 submit 根本开不了。
⇒ 判跨服**先看 `CrossServerRank` 那一列**，再看 ActvType 集合；写清单时把 `ac/rk` 两个值直接从表里抄，别推。

### ③ 顺带：按 `--groups` 筛活动会漏掉不同活动组的同期内容
挖孔挂 **`ActvGroup 167`「海底探秘」**，与周年庆的 147「周年巡航」/148「周年狂欢」是
活动列表里**并列的独立入口**，只是排在同一时间段。
`x3_actv_deploy_plan.py --keyword 周年庆 --groups 147,148` 一条挖孔都扫不到
（这就是它最初没进 W4 清单的原因）。⇒ **排期是按「时间窗」排的，筛活动别只按活动组/关键词**，
先问一句「这个档期还有别的线同期开吗」。

## 🆕 2026-09-24 代码复核：只有 `ActvGroupSchedule` 会自动带出活动
- 服务端建子活动只有 `CreateGroupActivityIds()`（Center `CrossServerActivityBasicMeta.cs:243` / Game `ServerActivityBasicMeta.cs`），数据源只有 `CActvGroupSchedule`。
- `ActvOnline__ActvEmbeddedTask`（HostActvID→ChildActvID，带 HideChildEntry）**只有客户端用**（`Entity/Player/Activity/ActivityMeta.cs:811`），作用是把子活动嵌进宿主界面显示、藏掉子活动自己的入口，**不建活动**。
- ☠ 两张表可能指向不同的宿主：挖孔 `103906` 由 `108501` 带出（GroupSchedule），却嵌在 `101040` 的界面里显示（EmbeddedTask）⇒ 这两个宿主必须一起上。
- 判定某个 cfg 会不会被自动带出：`git grep -w <cfg>` 扫全部 tsv，只有它出现在 GroupSchedule 的子列（col5）才算。备注写的「绑定XX」不算，EmbeddedTask 里的关系也不算。

## 导表「时间控制器ID:0 不能是0」的两种过法（10-14）
- 子活动（如每日充值任务 ActvType 39）：在 ActvGroupSchedule 加一行绑定到宿主（照 10753：100614→103907），进了 ScheduleActvIDSSet 就跳过检查。
- 独立的 TC=0 节日活动（如每日礼包 ActvType 29）：要把 AO 号加进 `gdconfig/Tools/table_exporter/PostProcessData.py` 的 `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS`（先例 103012/103013/103014）。

- 11-10 补（钓鱼每日豪礼）：子活动除了 GroupSchedule 跟主活动开关，还可用 `ActvEmbeddedTask`（Host→Child，HideChildEntry=1 不占入口）嵌进宿主页。客户端只有类型 5 任务模板 `UIActvTaskTemplate.cs:101-128` 会列出嵌进来的子活动；**宿主自己也是嵌入子页 = 两层嵌套，无先例，必须实机确认**，失败就退回独立入口（HideChildEntry=0）。先例：挖孔 103913 嵌进累充 101048（顶层类型 5）。
