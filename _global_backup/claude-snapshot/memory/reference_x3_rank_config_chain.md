---
name: x3-containskey
description: X3 排行榜(Rank)完整配置链路 + ErrCodeRankInvalidType(CRankCfg.ContainsKey失败)的排查法
metadata: 
  node_type: memory
  type: reference
  originSessionId: 33fe5727-08d6-48d3-80a0-91952eddfd74
  modified: 2026-08-24T03:31:34.261Z
---

## 排行榜完整配置链（新增/换皮排行榜必齐这几张表，缺一不可）

| 环节 | 表 | 说明 |
|---|---|---|
| 榜定义 | `Rank__RankCfg.tsv` | col0=ID(=客户端请求的 rankType)，col3=RankType类别，col14=上榜条件，col6=榜最大长度 |
| 奖励槽 | `Rank__RankRewardSlotCfg.tsv` | col1=RankCfg ID，col2/3=名次区间，col4=Reward组ID |
| 奖励内容 | `Reward__Reward.tsv` | RankRewardSlotCfg.col4 指向的组 |
| 活动挂载 | 各活动表(如 `ActvCrafting`.col6=RankID / `ActvOnline.RankID`) | 把榜挂到具体活动 |

世界杯开箱本服榜实例(2026-06)：RankCfg **1006** + slot 100424-100430(→奖励组30591-30597) + ActvCrafting 1516 col6=1006。

## ★ 世界榜(全服一池)的成立条件＝活动跨服部署，不是 RankCfg 说了算（2026-08-06 马戏寻宝实证）
- 分数上报链：`ActivityMeta.UpdateActivityRankScore(rankType, activityId, …)` → `RankMeta.SetTotalScore(rankType, **activityId**, …)`——**榜按 activityId 聚合**。
- ⇒ 同一 cfg 按服各自部署（across=0）＝每服一个 activityId＝**N 个独立榜**；要"世界排名"一个池，**必须 iGame across=1 让所有服共享同一实例**（开箱 101026/榜2003 同构）。RankCfg 里的 type12"全服积分排名"、名字"世界排名"都只是标签，不产生聚合。
- 案例：马戏团寻宝 103101（Type81 单服类型/四集合皆无）跨服部署全项目首例——玩法纯玩家侧无服务器共享态所以可行；单 14476。

## ★ 皮肤排行榜清单与收钱口径（2026-08-24 实查，估「榜奖改池奖会少收多少」先读这段）
- **X3 节日限定皮=开箱/转盘活动跨服 TopN 榜奖 + 池内彩票级大奖双轨**（稳拿只有冲榜一条路）。已投清单：榜172情人节开箱Top20永恒誓约赛米拉 / 177春节开箱Top20红绸剑姬 / 1005世界杯福箱Top20足球宝贝 / 2003马戏福箱Top20魅影魔术师琥珀 / 169·171尼罗大转盘尼罗王后 / 612周年Top3盛宴礼服柳柳 / 192马戏寻宝Top100旋转木马(装饰)。
- **查法链**：皮肤道具(Item描述含"皮肤") → Reward(组=col2,道具=col4) → RankRewardSlotCfg(col2=RankID,col5=Reward组) → ActvOnline col20=RankCfg 反查活动。开箱线 iap 族查法＝ActvCrafting col1=钥匙道具 → Reward 含该道具的组 → Pack.col13 反查礼包（链式付费+锚点，如马戏=211036-44偶数+13025-28）。
- **实测集中度（口径=该线付费额Top20为榜名代理）**：春节 $8.5k/总$12.8k=66% / 世界杯 $9.7k/$19.3k=50% / 马戏(在跑) $9.5k/$16.1k=59%。**冲榜溢价=Top20−20×(排21-60均值)≈$7k/期·线，三期高度稳定**；榜首单人$740-1,415。→ 榜奖改池奖/直购的收入敞口按 $7k/线 估。

## ★ ContainsKey 报错排查（ErrCodeRankInvalidType）

报错链：客户端 `RankMeta.cs`/`RankData.cs` 和服务端都做 `CRankCfg.ContainsKey(rankType)` 校验，失败→ `ErrCodeRankInvalidType`。
- **key 是 RankCfg 的 ID（col0）**，不是 col3 的 RankType 字段。`CRankCfg.Configs` = `map<int,CRankCfgCfg>` 按 ID 建字典(RankCfg.cs 反序列化 `tmpConfigs.Add(k,v)` 的 k=proto map key=ID)。所以 client 请求的 rankType 值 = 榜的 ID(如1006)。
- 另有 `RankType2TypeIDs` map(RankType类别→ID列表) + 服务端 `RankType.XxxRankTypes.Contains()` 按 col3 类别路由，与 ContainsKey 的 ID 校验是两码事，别混。

**排查顺序（按概率）**：
1. **客户端过校验但服务端报错 = 两边 CRankCfg 不一致**(最常见)：多半**服务端跑的是旧导出 bytes**，没重载含该榜的最新提交。配置在 dev 上≠部署的服已加载。验证=`!gm ReloadGameServer` 热更最新配置(见 [[reference_x3_local_server_truth]])，或查服加载的导出版本。
2. 活动过期被清理→客户端还在请求旧 rankType。
3. RankConst.cs 新增了 rankType 常量但 RankCfg 表没对应行。
4. 上层传了不在表中的 rankType 值——**先看客户端日志里实际请求的 rankType 具体值，再去 RankCfg 表确认该 ID 是否存在**。

**关键判据**：配置在 dev 上齐全(RankCfg行+slot+reward+活动挂载) + 导表 SUCCESS ⇒ "配置少了"基本排除，转查**部署/导出同步**(服是否重载)而非配置本身。

**How to apply:** 排行榜报 InvalidType 先确认是不是 ID(col0) 在 dev 配置里存在；存在就别再翻配置，去查服务端有没有加载最新导出。详见 [[reference_x3_score_activity]]。

## 「最低上榜积分」= `Rank__RankCfg` 的 `RankCondition` 列（2026-09-02 实证：设计案常写、配置常漏）

`Rank__RankCfg.tsv` 第 **`[14]`** 列 `RankCondition`「上榜条件」，注释原文：
> 个人积分达到指定值才可上榜，**支持不填**。适用类型：**6=活动排行榜 / 8=公会活动排行榜 / 12=跨服排行榜**

☠ **「支持不填」= 漏配不会报错、导表也不拦**。实例：弹弹乐本服榜 `2009`(type=6) / 跨服榜 `2008`(type=12)
两个都是空的，而设计案明写「最低上榜积分 本服 500 / 跨服 1800」⇒ 等于门槛没生效、谁都能上榜。
⇒ **凡设计案里出现「最低上榜积分 / 上榜门槛」，落配置时查这一列**；
   别把 `[6]` `MaxRankSize`（排行榜最大长度，如 100）当成门槛——两回事。

**同表其它易混列**：`[3]`=RankType（6 活动本服 / 12 跨服）`[6]`=MaxRankSize `[10]`=MailID `[14]`=RankCondition。
**名次段与奖励**在 `Rank__RankRewardSlotCfg.tsv`：`ID | RankType | RankSlotBegin | RankSlotEnd | RewardID | 备注`。
⇒ **判「某件奖励发到第几名」看 `RankSlotEnd` 的最大值**，不是看 `MaxRankSize`
（弹弹乐两件"榜单独占"永久外显原本铺到 `RankSlotEnd=50`，设计只给 Top10/Top20）。

## ★ 怎么「砍掉」一个活动的排行榜（2026-09-02 周年寻宝实操）

**正确姿势 = 只清 `ActvOnline` 两个字段，不用删表行**：
| 列 | 字段 | 操作 |
|---|---|---|
| field[18] | `CrossServerRank` | 清空 |
| field[20] | `RankID` | 清空 |

☠ **只清 `RankID` 会被导表拦死**：
`Exception: itemID: <AO> CrossServerRank时RankID不能为0`（`Tools/table_exporter/def/actvonline_def.py:222`）
⇒ **两个字段必须一起清**，顺序无所谓。

✅ **服务端本身有保护**，清空即不生效、不会报错：
`ActivityMeta.PioneerCity.cs:211` → `if (cfg.MainRankID > 0) UpdateActivityRankScore(...)`
（`MainRankID` 就是 `RankID` 列；其他玩法的榜上报也是同样的 `> 0` 守卫）。

**`Rank__RankCfg` 那一行和 `Rank__RankRewardSlotCfg` 的名次段行可以留着不删** ——
没有 AO 引用它们就是孤儿配置，不影响导表，而且要恢复只需把两个字段填回去。
只有在"这套榜以后都不用了"时才删行。

**判断连带影响**：砍榜前先查该榜发的**独占道具**还有没有别的渠道。
实证：砍周年寻宝榜(2014) ⇒ `1230 万能互动信物` 从 46 个/服 掉到 28 个/服（只剩福箱两条全服榜各14）；
头衔冠不受影响（福箱池2全服榜也发盛宴三冠）。查法 = `x3_currency_channel_map.py <道具ID>`。

## ★ 砍榜有两种姿势，别搞反（2026-09-07 弹弹乐删海域排名补充）

| 砍的是 | 清哪里 | 导表会不会拦 |
|---|---|---|
| **AO 主榜**（跨服 / 世界榜） | `ActvOnline` field[18] `CrossServerRank` + field[20] `RankID` **两个一起清** | 只清 RankID 会被 `actvonline_def.py:222` 拦死 |
| **玩法内容表自带的本服榜**（本服 / 海域榜） | 只清内容表那一个字段（弹弹乐 `ActvMarble.ServerRank` col20；福箱 `ActvCrafting.ServerRank` col6） | 不校验，清了静默不显示 |

⇒ 界面上两行榜要删一行，先分清**那行是 AO 出的还是内容表出的**：
`AO.RankID → 跨服/世界榜`；`内容表 ServerRank → 本服/海域榜`。清 AO 会把世界榜一起干掉，这是最容易搞反的一步。
两侧都有 `> 0` 守卫（`UIActvMarble.RefreshRanks` / `ActivityMeta.Marble.cs:204`），清字段安全、不用删 RankCfg 行。

## ☠☠ 2026-09-15 线上事故：清「内容表 ServerRank」把榜结算一起清掉了（上一节那句"清了静默不显示"是错的）

**事故**：2740 服尼罗大转盘（AO `101023`，ActvType=10）本服榜 `169` 到点**整个没结算**——Top1/2/3 的皮肤 `Item_5302301` 0 人拿到、第 4-100 名的加速 0 人拿到，**一条错误日志都没有**。同一秒的活动关闭道具回收（`item_op_activity_close_item_recycle`）却正常跑完。2300~2730 共 45 台服全部正常，2740 是断点。

**根因链（三件事叠起来才炸，缺一不炸）**：
1. `ActvType=10 大转盘` 自 2026-06-30（client `208d589a7f9`）起进了 `ActivityConst.CenterHostedSingleActivityTypes` ⇒ TimeCycle 排期建出来的实例走 **Center 托管单服活动**，本服拿到的是镜像实体、`ServerActivityBasicData.isGlobal = true`。
2. `ServerActivityRankMeta.CheckCanHaveRank()`（`server/GameServer.Hotfix/ServerActivityMeta/`）在 `if (Master.IsGlobal)` 分支里，**转盘只认 `ActvLuckyWheel.ServerRank > 0` 这一个条件**：
   ```csharp
   case ActivityConst.TRIGGER_TYPE_LUCKY_WHEEL:
       if (CActvLuckyWheel.I(cfg.ContentID)?.ServerRank > 0) return true;
       break;
   ...
   return false;      // ← 认不下来就整个不管这个榜
   ```
   **它不看 `ActvOnline.RankID`**（`MULTI_STAGE_RANK` / `SLG_METEOR_WAR` 两个分支才有 `HasLocalRank(cfg.RankID)` 兜底，转盘 / `CRAFTING` 漏了）。
3. 2026-09-02 配置提交 `48c307d8「X3NEW-修复黄金卷轴重复海域排名入口」`把 `ActvLuckyWheel__ActvLuckyWheel.tsv` 行 `1023` 的 `ServerRank` 由 **169 → 空**（本意只是去掉界面上重复的那一行榜入口）。

⇒ `CheckCanHaveRank()=false` 之后三件事**同时静默失效**：
- `SendActivityRankReward()` 第一行就 `return` ⇒ **到点不发奖、不打日志**
- `HandleActivityRankInfo()` 不再 `SetRankExtraData(Master.EndTime, …)` ⇒ 榜只在玩家第一次上分时被 `RankModule.CreateNewRank` **懒建**，而懒建的 `endTime = 0`（`RankModule.cs` `CreateNewRank`，只有黑市榜例外）⇒ `ServerRank.StartEndTimer()` 撞 `if (Data.deleted || EndTime <= 0) return;` ⇒ **榜自带的兜底定时器也永不启动**
- `extraData.activityCfgId = 0` ⇒ 就算强行结算，邮件里活动名是空串（`MailMgr.Send.cs` 会打 `ActvOnline cfg missing`）

**为什么界面上看着一切正常**：榜照样懒建、照样上分、玩家照样看得到排名，只是到点什么都不发。**没有任何报错**。

**为什么恰好卡在 2730/2740 之间**：TC1023 = 开服第 19 天开、10 天，实例在活动**开启那一刻**建。配置 09-02 13:53 进 master、**09-03 07:21 UTC 的全服部署（iGame 维护单 1882，224 服）带上线**。
- 2730：实例 09-02 00:00Z 建，当时 `ServerRank=169` ⇒ 榜被正确注册、`endTime` 落库 ⇒ 09-03 重启后 `ServerRank.InitFromData` 重新挂上定时器 ⇒ 09-11 23:59:59Z **靠榜自己的定时器**结算成功 ✅
- 2740：实例 09-04 00:00Z 建，已是空值 ⇒ 两条路全断 ❌
- ⇒ **同一配置改动，按"活动实例创建时刻"分服生效，不是按活动结束时刻**。老服全好、新服全坏，且**坏的会随开服节奏一台一台往后滚**。

### 教训（通用，不止转盘）
1. **`内容表.ServerRank` 不只是"显不显示那行榜"，在 Center 托管单服活动里它还是"本服榜归谁管"的授权位**。上一节「清了静默不显示，安全」只在 `isGlobal=false` 的活动上成立；`ActvType ∈ CenterHostedSingleActivityTypes`（推币机 65 / 转盘 10 / 陨星之争 68）**清它 = 连榜结算一起关掉**。改这一列前先查活动类型在不在这个集合里。
2. **"配置改完当天没事" ≠ 没事**。周期性活动（TimeCycle 按开服天数）的实例是逐服滚动创建的，一次配置改动的爆炸半径要按**未来两周内还会新建实例的所有服**算，不是按当下在跑的服算。
3. **排查"某服某榜没结算"的最快判据**：`ods_user_asset` 里按"该榜独占奖励道具 + `reason_id='Mail'` + `reason_sub_id=RankCfg.MailID`"按服横扫一遍（见 `KB` 取证脚本 q2/q4/q8 口径）。发得出来的服 = 结算跑了；整服 0 = 结算根本没跑。**别用玩家邮箱接口判**——iGame `/ark/player/{uid}/mail` 只留最近 200 封且已领取的会消失，证不了"邮件没产生"。
4. **回收跑了 ≠ 榜结算该跑**。回收是玩家侧 `ActivityMeta.RemoveActivity → RecycleActivityItem`，榜结算是服务器侧 `ServerActivity.OnActivityTimeEnd → ServerActivityRankMeta`，只共用"活动到点"这一个事件源，之后完全分叉。
5. **`RankModule.SendRankRewards` miss 时无 else 无日志**，`CheckCanHaveRank` 返回 false 也无日志 ⇒ 这类故障在日志里**完全隐形**，只能靠数据横扫发现。

**相关**：[[reference_x3_server_activity_duplicate]]（服务器活动/Center 托管）· [[reference_x3_actvtype_enum]] · [[feedback_config_finding_check_referrers_first]]

## ☠ 新建/换皮榜必查 `NeedSendMailReward` 三件套（2026-09-17 挖孔海底探秘实证）

`Rank__RankCfg.tsv` 里紧挨着的三列，**克隆别的榜时极易只抄前半段**：

| 列 | 字段 | 说明 |
|---|---|---|
| `[9]` | `NeedSendMailReward` | 0=不发奖励邮件、1=发 |
| `[10]` | `MailID` | 榜奖邮件模板（福箱/挖孔都用 `1000018`） |
| `[11]` | `MailMaxRankNum` | 邮件里展示前 N 名（福箱=3） |

挖孔榜 `2085` 建出来时这三列是 `0 / 空 / 空` —— **榜照样上分、名次照显、到点一封邮件都不发**，
和上面那条 2740 事故一样属于"界面全对、结算静默为零"的家族。
⇒ **克隆榜时把 `[9][10][11]` 和 `[14] RankCondition` 一起当必填四件套核一遍**，
别只核 `RankRewardSlotCfg` 的名次段和 Reward 组内容。

顺带：`[1]` 是备注列（福箱写「活动-26周年庆-福箱池1-全服积分排名」），
挖孔建的时候留空了 —— 备注空会让后面的人按 `[2] RankName` 猜活动，容易认错榜。


## ⚠ 榜分来源可能在**代码**里，不在配置里（2026-09-22 挖孔实证）

查「这个榜的分怎么来的」别只翻配置链。挖孔（`108501` / `RankID=2085`）的榜分完全由服务端代码决定：
`ActivityMeta.DigKeys.Resolver.cs:422 GetDigKeysRankScore()` 返回**主线关卡号**，
由 `ActivityMeta.DigKeys.cs:294` 在每次通关后 `UpdateActivityRankScore(cfg.MainRankID, ...)` 上报。
⇒ **判断顺序**：先 grep `UpdateActivityRankScore` 看谁在上报、传的什么，再去看配置。
📌 `UpdateActivityRankScore` 是**覆盖式**（SetTotalScore）不是累加式，改口径时调用方必须自己维护累计值。
详见 [[project_x3_digkeys_porting]]「两套互不相干的积分」。


### ✅ 更正（2026-09-22）：挖孔榜分已改为累计消耗
`023e3472b07` 已把 `GetDigKeysRankScore()` 改成 `return digData.totalCostNum;`（累计消耗 CostItem）。
上面「返回主线关卡号」的描述作废；但**「榜分来源在代码不在配置」这个判断顺序仍然成立**。
