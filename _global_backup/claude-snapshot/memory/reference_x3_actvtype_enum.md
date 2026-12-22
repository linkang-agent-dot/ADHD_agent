---
name: x3-actvtype
description: X3 ActvOnline.ActvType 数字→玩法的权威定义位置，及世界杯/周卡重编号(64→71/63→70)踩坑
metadata: 
  node_type: memory
  type: reference
  originSessionId: 33fe5727-08d6-48d3-80a0-91952eddfd74
  modified: 2026-07-21T11:41:52.895Z
---

## 权威枚举位置（查 ActvType 数字含义先看这里）

`C:\x3-project\client\Assets\Scripts\CSShared\Common\Const\ActivityConst.cs`（client/server 共享，CSShared）。
**别信 server 端 handler 文件里的注释**——如 `ActivityMeta.WeeklyCard.cs` 顶部写「自选周卡 ActvType=63」是**过时残留**，真值见上面 const。

部分关键值（节日付费类）：
| ActvType | const | 玩法 |
|---|---|---|
| **15** | **CRAFTING** | **开箱抽奖（节日开箱：元旦101513/情人节101514/春节101515/世界杯101516）——⚠️名实不符大坑：const 叫"制作活动"是历史名，搜 Box/Chest/开箱全落空；客户端类=UIActvCrafting** |
| 60 | MECHA_WHEEL | 双圈机甲转盘 |
| 61 | NEW_QUEUE | 新兵排队充值 |
| 63 | CHAIN_PACK | 链式礼包（阶梯礼包，如装饰阶梯礼包 106101/106103） |
| **64** | **CHOICE_GIFT_PACK** | **三选一礼包**（读 `ActvPack.PackList`） |
| 65 | COIN_PUSHER | 推币机 |
| 67 | RED_PACK | 联盟红包 |
| 70 | WEEKLY_CARD | 活动自选周卡 |
| 71 | WORLD_CUP_GUESS | 世界杯竞猜（二选一助威礼包，**不读 ActvPack.PackList，改用 iGame customParam 两礼包池**） |

## ⚠️ 重编号踩坑（2026-06-22 zhangli commit 2c516fe）

世界杯竞猜开发期**借用 64（三选一礼包）号**，专用代码(X3NEW-1432)落地后 zhangli 把竞猜行批量 **64→71**、周卡 **63→70**。
- 坑：这次 batch **误把真三选一礼包 109002 一起 64→71**，导致它挂在世界杯竞猜 type 上、服务端无视它配的 ActvPack(PackList=2025003-006)→活动坏。正确值应留 **64**。
- 判 type 对错的硬法：① `ActvPack` 有 PackList = 走 64(三选一)，不是 71(竞猜)；② 看 71 桶里有没有名字/描述不是「竞猜」的行(那就是被误扫的)；③ 64 桶空 = 三选一被搬空的信号。
- 注：63/64/70/71 在重编号前后语义不同，看历史版本的「64」要先确认是哪个时间点的号。

**How to apply:** 查 X3 某活动 ActvType 该填几，先读 `ActivityConst.cs`(client CSShared) 拿数字↔玩法，别用 server handler 注释；遇到世界杯/周卡相关 type 警惕 64↔71、63↔70 的重编号历史。详见 [[reference_x3_config]]。

## 2026-08 新增号段（周年庆块A 实查补登）

| type | 常量 | 玩法 | 备注 |
|---|---|---|---|
| 82 | `ACTV_TYPE_BP_FUND` | **BP集结奖励(基金)** —— 马戏叫「星光集结」AO 108201 | 见下 |
| 83 | — | 扭蛋机（马戏 101027 族） | |
| 84 | — | 限时抢购 | |
| 86 | `ACTV_TYPE_MARBLE` | 庆典弹弹乐 / 弹珠 GACHA（AO 101030 + `ActvMarble` 8501） | 2026-08-17 登记簿占号 |

### ActvType 82 (BpFund) 速查 —— 别当成普通 BP(22)
配置链：`ActvOnline.ContentID` → `ActvBpFund__ActvBpFund`（7 列：ID / IsOn / Pack(付一\|付二) / RewardGroup / ServerRewardGroup / TaskID / BuyLv）
→ 等级轨 `ActvBpFundReward`（Level / Count累计分 / Free / Purchase1 / Purchase2 / **UpgradePrice 买级钻**）
→ 全服轨 `ActvBpFundServerReward`（BuyCountCondition 全服购买人数 / UnlockPack 超值档解锁包 / Reward / PremiumReward）
积分来源 = `ActvScoreTask` id 列表（与 ActvType 22 共用同一张任务表，**同一份玩家行为会同时喂多个 BP**）。

- 🔴 **三档不叠加**：`purchased |= (int)rewardType` 位掩码（`GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.BpFund.cs:159`），
  买付费二**不含**付费一轨 ⇒ 算 ROI 必须**按轨单算**。
- **TC=0 合法**：`ACTV_TYPE_BP_FUND` 在 `PostProcessData.py:1691` 的 `SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE` 里，排期靠 iGame。
- 全服人数是**跨服权威值**：Center `CrossServerActivityBpFundMeta` 维护，本服 `ServerActivityBpFundMeta` 镜像广播；
  每玩家每活动**只计一次**（首个付费位跃迁时 +1），重登/再买不重复计。
- 换皮取号：整族走**独立命名空间**（AO `1082xx` / ContentID+Pack `8200xx` / 轨道组 `82011-82022` 风格），
  别硬塞进 `1022xx`（那是 ActvType 22 的段）。周年庆就因为任务书写成「对位福箱BP 102250」而预留错了 102259/102261。

## ★ 87 = TRIGGER_TYPE_GIFT_SHELF「活动直购礼包位」（2026-09-01 新增，⚠️登记簿占号未确认）
**用途**：纯礼包壳 —— 没有玩法、没有界面、没有 Req/Ack 协议、没有自有配置表。唯一职责 = 被 **iGame 提单部署**后，让 `ActvOnline.ActivityBoundPacks` 里的礼包**立即下发 + 拍脸**，活动下线即回收。解决的是「PackType=1 单包直购想让后台一开就上线」这个既有机制的空缺（原来只有 ChainPack 有这条链）。

**为什么它比扭蛋机那套（17文件1170行）小一个量级**：不需要 msgid / activity.proto 的 ActivityItem tag / 两处生成 C# / Condition 类 / UI / 自有表。`mTriggerConditions` 取不到该 type = null，`AddNewActivityIds` 安全跳过。

**实际改动 = 5 处**
| 仓 | 文件 | 改什么 |
|---|---|---|
| x3-project | `client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs` | `TRIGGER_TYPE_GIFT_SHELF = 87` + 加进 `SingleServerActivityTypes`（**不**进 `CenterHostedSingleActivityTypes`，无 Center 态） |
| x3-project | `server/.../PlayerMeta/Gift/GiftMeta.Activity.cs` | 新增 `CreateActivityBoundGift` / `RemoveActivityBoundGift`（幂等判据抄 `CreateChainGift`：endTime 未变直接返回，防登录重入清零限购） |
| x3-project | `server/.../PlayerMeta/Activity/ActivityMeta.cs` | `AddNewActivityIds` 的 ChainPackID 分支旁创建、`RemoveActivity` 的对称位置回收 |
| gdconfig | `Tools/table_exporter/def/actvonline_def.py` | `ACTV_TYPE_GIFT_SHELF = 87` + 加进 `SINGLE_SERVER_ACTIVITY_TYPES` |
| gdconfig | `Tools/table_exporter/PostProcessData.py` | ☠**两处**：函数内**本地**再声明一遍 `ACTV_TYPE_GIFT_SHELF = 87`（该文件只 import 三个名字，其余 ACTV_TYPE_* 全是**局部重声明**，不加就 `NameError`）+ 加进 `SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE`（这样 `TimeController=0` 不用配 TimeCycle 行） |

**参与下发的 PackType 走配置不写死**：`ConstCfg.ActivityBoundGiftPackTypes`（int[]，ConstCfg 是 key-value 表 → 加一行零结构变更；导表已生成 `repeated int32 ... = 694 // [ServerOnly]`）。留空 = 完全退化成原有的「只做可购门控」，零回归。

**配置行范式**（ActvOnline 106106/106107，模板抄 106104 马戏装饰阶梯）：
`ActvType=87 · IsOn=1 · TimeController=0 · PlayerLv=6,99 · ActivityBoundPacks=<packID> · ContentID/ActvRule/ActvIcon/ActvImg/ChainPackID/GroupId/CalendarBg 全空`（不露活动入口，礼包自己有主界面入口+拍脸）。服务器活动三条硬约束照手册：`TriggerType` 空 / `RechargeAmount` 空 / 不绑玩家 TC。

⏳ **未验证项（诚实标注）**：① 号位 87 未在登记簿核（前人加 86 时同样撞 GitLab 401，留的 TODO 写法照抄了）② 服务端三工程 `dotnet build` 没跑（sparse worktree 要先建 client→server junction）③ 客户端拿到未知 ActvType=87 的活动数据会不会在活动列表报错，要 Unity 验。

## ★判「这活动要不要按跨服部署」＝ `ActivityUtils.IsCrossActivity`（2026-09-10 读码）
```csharp
return cfg.CrossServerRank || ActivityConst.CrossServerActivityTypes.Contains(cfg.ActvType);
```
**两个条件是「或」**——只看 `ActvOnline.CrossServerRank` 会漏判。

`CrossServerActivityTypes`（`ActivityConst.cs:363`）＝
| ActvType | 常量 | 说明 |
|---|---|---|
| 19 | `TRIGGER_TYPE_INVADE` | 入侵 |
| 20 | `TRIGGER_TYPE_KVK` | KVK |
| 24 | `TRIGGER_TYPE_CROSS_PREPARE` | 跨服准备阶段 |
| 30 | `TRIGGER_TYPE_KVK_SEASON` | KVK 赛季 |
| 50 | `TRIGGER_TYPE_WISHING_POOL` | 许愿池 |
| 53 | `TRIGGER_TYPE_GVG` | GVG |
| 68 | `TRIGGER_TYPE_SLG_METEOR_WAR` | 陨星之争/抢车位 |
| **82** | **`TRIGGER_TYPE_BP_FUND`** | **BP集结奖励(基金)** —— v6.2 起跨服人数计数走 Center 单点，需各服 activityId 一致 |
| **90** | **`TRIGGER_TYPE_AC`** | **2026-09-21 补漏**——本表此前只列到 82，实际集合含 90；解法见下方「怎么重解这两个集合」 |

- **实证**：周年庆 `108202` 星光集结 W2 的 `CrossServerRank=0`，但 ActvType=82 在集合里 ⇒ **它是跨服活动**，
  必须走跨服部署，单服 submit 会报 `cross activity not supported by this GM`。只看配置表那一列会判成单服、提单必失败。
- **iGame 提单的两个参数别混**：`acrossServer`＝要不要走跨服部署（按上面判据）；`acrossServerRank`＝有没有跨服排行榜。
  W1 实证：酒馆 `10071706`/福箱 `101031` 是 `1/1`（有跨服榜）、许愿池 `105015` 是 `1/0`（跨服但无榜）。
  ⇒ **BP基金型（82）照许愿池填 `1/0`**，它按跨服人数解锁档位，不是榜。

### ★两个集合的权威重解法（2026-09-21，别照抄本表的数字）
集合体在 `client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs`，但**里面写的是常量名不是数字**，
而常量 `TRIGGER_TYPE_* = N` 定义在 CSShared 下的**别的文件**里 ⇒ 只 grep 集合体只能拿到名字，数字要跨文件解。
一条命令解完两个集合：

```python
import io,re,glob
names_of=lambda blk: re.findall(r'TRIGGER_TYPE_(\w+)', re.sub(r'//[^
]*','',blk))
s=io.open('client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs',encoding='utf-8').read()
val={}
for f in glob.glob('client/Assets/Scripts/CSShared/**/*.cs',recursive=True):
    for m in re.finditer(r'TRIGGER_TYPE_([A-Z_0-9]+)\s*=\s*(\d+)', io.open(f,encoding='utf-8',errors='ignore').read()):
        val.setdefault(m.group(1), int(m.group(2)))
for name in ['CrossServerActivityTypes','SeaAreaActivityTypes']:
    blk=re.search(r'HashSet<int>\s+'+name+r'\s*=\s*new HashSet<int>\(\)\s*\{(.*?)\};', s, re.S).group(1)
    print(name, sorted({val[n] for n in names_of(blk)}))
```
☠ 别用 `s.index('<集合名>')` 定位——该名字先出现在上方注释里，会截到错的块（2026-09-21 首次就这么错过一次，两个集合都解成 `[12]`）。

**2026-09-21 实解结果**：
- `CrossServerActivityTypes` = **{19, 20, 24, 30, 50, 53, 68, 82, 90}**
- `SeaAreaActivityTypes` = **{6, 7, 8, 12, 15, 17, 28, 35, 43, 47, 51, 52, 59, 67}**
  （SINGLE_STAGE_RANK 6 / MULTI_STAGE_RANK 7 / EXERCISE 8 / UNION_SINGLE_RANK 12 / CRAFTING 15 / FISHING 17 /
   VOYAGE 28 / RANK_POWER_CAP 35 / HERO_SECRET 43 / HERO_SKILL_SELL 47 / HERO_SKILL_TRY_OUT 51 / DWARF 52 /
   WONDER_SCORE 59 / RED_PACK 67）

**海域集合为什么也要一起记**：它决定**一张 iGame 单落到服上开出几个活动实例**——命中即
`foreach (originSeaArea in GetMapMergeOriginSeaAreas())` 各建一套。周年庆常用件里
`101031` 福箱(15) / `10071706` 酒馆(7) / `102806`·`102805` 大富翁(28) 全是海域型。
详见 [[reference_x3_actvgroupschedule_binding]]「一张主活动单到底开出几个实例」。
