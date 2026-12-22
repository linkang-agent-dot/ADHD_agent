---
name: reference-x3-flashsale-config
description: X3 限时抢购(ActvFlashSale)三表结构与七个坑——改抢购货架/数值前必读
metadata: 
  node_type: memory
  type: reference
  originSessionId: 5790abd8-04b9-4633-bff8-b71ee5960b77
  modified: 2026-09-09T07:44:25.391Z
---

# X3 限时抢购 `ActvFlashSale` 配置结构（2026-09-09 W3 货架重构实证）

## 三张表

| 表 | 作用 | 关键列 |
|---|---|---|
| `ActvFlashSale__ActvFlashSale` | 每期一行（W1=`8205` / W3=`8206`） | `[10]PackGroup`（指向档位表的 Group）· `RaffleTicketItemId` · `SkinBoxItemId` |
| **`ActvFlashSale__ActvFlashSalePack`** | **货架档位表，一档一行** | `[0]Id` `[1]Group` `[2]PackId` `[3]PriceType` `[4]Price` **`[5]GlobalLimit`** `[6]Sort` `[7]备注` |
| `ActvFlashSale__ActvFlashSaleReward` | 抽奖池 / 助力奖 | — |

链路：`ActvOnline`(101037/101038) → `ContentID`(8205/8206) → `ActvFlashSale.PackGroup`(82051/82061)
→ `ActvFlashSalePack` 各档 → `PackId` → `Pack.col13` → `Reward` 组

W1 档位 Id = `8205xx`、W3 = `8206xx`；Pack/Reward = `211126-211141`(+`211143/211144` 罗盘档)。

## ☠ 七个坑

### 1. 真正生效的全服限量在 `ActvFlashSalePack.GlobalLimit`，不是 Pack 表
🔴 **2026-09-09 更正**：我原先写的「`Pack.col39` 那个 999 是 Pack 层限购」**是错的** ——
`Pack[39]` 是 **`Priority`**（那些 999/1000/845 是优先级，不是限购数）。
Pack 层限购真列 = **`Pack[20] BuyCount`**（0-idx）。结论不变：抢购限量看档位表，Pack 层不生效。
⚠️ 而且 `BuyCount` **也不是「总限购」**：实测 `211116` 标 1 却全服 2.0 笔/人、
`211109` 标 1 却能每天领一次 ⇒ 语义是「每周期」，周期由投放侧决定，**判限购别只看 Pack 表**。
Pack 列位权威表 → [[reference_x3_config_library]]（**该表有 92 行表头**，按常规表第 5/6 行读列名全错位）。
实测 W3 限量是 `20/15/12/12/8/10/10/10`（各档不同），全在档位表里。
⇒ 改限量改档位表，改 Pack 表白改。

### 1-b. 🔴 抢购有**两种限购**，别只看一个（2026-09-10 补：我原先只记了 GlobalLimit）

| 字段 | 含义 | 26周年庆实测值 |
|---|---|---|
| **`ActvFlashSale[3] PersonalLimitPerWindow`** | **每人每档每场限购** | **1** |
| `ActvFlashSalePack[5] GlobalLimit` | **全服**限量 | 20/12/8/8/8/10/10/10/10 |

两者是不同维度：`GlobalLimit` 是全服抢完就没，`PersonalLimitPerWindow` 是单人每场只能买一次。
⇒ 问「限购」先分清问的是哪个；测单人限购的重置看**场次边界**，不是日切。

### 1-c. 抢购是**场次制**，一天三场（`ActvFlashSale` 表自带，别去猜 TimeCycle）

    [1] ScheduleOffsets  场次开始偏移 = 7200|36000|64800   ⇒ UTC 02:00 / 10:00 / 18:00
    [2] Durations        场次时长     = 7200|7200|7200      ⇒ 各 2 小时

（`8205` 行备注写得很清楚：「每日3场 UTC 2:00/10:00/18:00 各持续2h；每人每档限购1次」——
**这张表的备注列是可信的**，与 `ActvFlashSalePack` 那些常年不同步的 ROI 备注不一样。）
- 本地测场次/限购重置：`GMGetServerTime` 读当前 → 算到某场开始前几秒 →
  `GMSetServerTimeOffset <yyyy-MM-dd/HH:mm:ss>`（**持久化**、**不能 rewind**）。
  ⚠️ 场次重置≠日切重置：跳几小时不跨 `00:00` 不会触发日界驱动的逻辑。
- 服务端场次边界日志：`FlashSale window boundary push: uid=…, activityId=…`；
  客户端 `Editor.log` 里 `[CDCHK]` 的 `winStart/winEnd`（实测 `winStart`=UTC10:00/`winEnd`=UTC12:00
  正是第二场，与 `ScheduleOffsets` 的 36000 秒对得上）。

### 2. `Price` 列是 **PackPrice 表的行号**，不是美元数字
`105`=$4.99 · `111`=$19.99 · `116`=$49.99 · `115`=$99.99。
`PriceType=0` 走钻石（此时 `Price` 就是钻石数，如 500/2500）、`=1` 走 IAP（`Price` 是 PackPrice 行号）。
⇒ 看到 `Price=115` 别读成 115 美元。

### 3. 🔴 备注里的 ROI 跟 `x3_pack_rate_compare` 内置锚**不是一套**，差 2-8 倍
落表时按另一套锚算的（大概率 GSheet 道具表或马戏节那套）：

| 道具 | 备注用的锚 | 工具内置锚 | 倍数 |
|---|---|---|---|
| 万能传奇信物 52003 | 8000 | **1000** | 8× |
| 周年寻宝券 1228 | 2450 | **1600** | 1.5× |
| 航海罗盘 1057 | 722 | **500** | 1.4× |
> 🔴 2026-09-23 口径未统一：万能传奇信物 52003 单价在 memory 里有三个值——**1000 钻**（reference_x3_roi_valuation §十五 货架 0.5 个/$ = $2/个；reference_x3_flashsale_config 工具锚；reference_x3_agent_skill_repo「冲突 1」）/ **5000 钻**（reference_x3_roi_valuation §一 四道具交叉验证 = 官方价值表面值；reference_x3_progression_delivery_channels 荣耀牌店反推）/ **10000 钻**（numerical-manual 道具表：荣耀牌=100 钻 ⇒ 1 万钻）；另有备注锚 8000；用前现查：GSheet 道具价值表 52003 行（面值）+ `KB\方法论\tools\x3_pack_rate_compare.py` 的 UNIT 锚 + 纯售卖包实付单价，报数时写明用的哪本账；详见 skill `x3-reskin-port` SKILL.md（换皮数值章节）

同一档备注写 ROI 8.00、工具算 4.00。⇒ **判 ROI 只认工具/道具表，备注当历史留痕看**；
改数值时顺手把备注按工具锚重算，否则每次都对不上。
另外备注常年不同步（寻宝券量早从 2→10 了，备注还写 ×2）。

### 4. ☠☠ 各档 Reward 组的**行数结构不一样**，改数量前先数行
绝大多数直购档是 3 行（主道具 + 钻石 + VIP点数），但 **`211144`（$99.99 罗盘档）原本只有 1 行纯罗盘**
（`7c842709` 新增时就是"纯罗盘×200、全服限10"的特殊档）。
我按方案表改数量（200→250）后 ROI 只有 **2.50**，而方案要的是 5.50 —— 因为方案假设它有钻石+VIP。
⇒ **改档位数值前先 `awk '$2==<组>'` 数一下该组几行**，别假设同价位档结构一致。
补齐后（+钻50000 +VIP500）才是 275000 钻 / ROI 5.50。

### 5. ☠☠ 给**已有组**追加行，新行必须落在该组原号段内（连续）
`Tools/table_exporter/reward_def.py:139` 有硬校验「同一 `RewardID` 组的行 id 必须连续」。
`211143` 原行在 `41000568`，我给它补钻石+VIP 时新行用了 `161061xx` 号段
⇒ 导表直接 abort：`rewardID:211143 ID不连续, minID:16106191 maxID:41000568`。
正解：**整组迁到一个连续新号段**（`211143`→`16106202-204`、`211144`→`16106205-207`），
组间留空隙无所谓，只有组内连续是硬约束。
落表后自查一句（应输出 0）：

    python -c "import io,collections;g=collections.defaultdict(list)
    [g[c[1]].append(int(c[0])) for c in (l.rstrip('
').split('	') for l in io.open('tsv/Reward__Reward.tsv',encoding='utf-8')) if len(c)>2 and c[0].isdigit() and c[1].isdigit()]
    print(len([k for k,v in g.items() if max(v)-min(v)+1!=len(v)]))"

### 6. 改 i18n 包名要先分清「单键行 / 打包行」
`Text__Text.tsv` col0 会把中文相同的多个 key 用 `|` 打包成一行（如 `TXT_Pack_Name_211143|TXT_Pack_Name_211144`）。
脚本若「遇打包行跳过、然后按缺失新建」，会造出**重复 key**。
正解：打包行就地改行内值（两个 key 共享同一份译文时可以，本例两期同名正好合适），别新建。

### 7. 号段不同会埋下「未来互合串列」——qa 同步要按行 key 逐字节搬
qa 与 dev_festival 双向分叉，两边**各自重跑落表脚本**会因模板/空号段差异产出不同行 id 或不同行内容，
下次互合就是串列的种子。正解：df 先落，qa 用 `sync_fs_df2qa.py` 那种
**按行 id key 从 df 逐字节搬行 + 逐字节校验（必须 0 处不一致）**的方式同步。
脚本 → `KB\产出-数值设计\X3_周年庆\配置克隆脚本\sync_fs_df2qa.py`

## 🏗 两条购买路径（接管抢购模块必读，2026-09-10 读码实证）

服务端 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.FlashSale.cs`

| 路径 | 入口 | 谁在走 |
|---|---|---|
| **Gift 路径** | `FlashSaleOnBuyGift(giftId, cfgId)` (~440) | **钻石档和 IAP 档都走这条** |
| BuyReq 路径 | `OnFlashSaleBuyReq(req)` (~721) | **死代码** —— 客户端 2026-08-05 起不再发 |

- `CreateFlashSaleGifts` (~232) 给**两种档位都建 gift**（2026-08-05 改，注释里留了原条件）；
  客户端钻石档从 `FlashSaleBuyReq` **改走 `BtnBuy` 上的 `UIBtnPurchase` 标准件**，
  判据用服务端下发的 `pack.giftId`，**不用配置的 PriceType**（客户端注释明写）。
- ⚠️ `OnFlashSaleBuyReq` 里那套「先扣库存 → 再扣钻石 → 失败 `IncrRemain` 回滚」是**正确顺序但已不生效**。
  Gift 路径是 `GiftMeta` 先扣费发货，`TryDecrRemain` 失败只能打 warn 不能回滚
  （注释：「gift 已扣费/发货不可回滚」）⇒ 全服抢完的边界上会「钱扣了、货发了、库存记不上」。
- gift 有效期 = `activityItem.endTime`（**活动结束**，不是场次结束）；
  IAP 档靠换场 `RemoveFlashSaleGifts` + 重建来受场次约束。

## 🔴 未修 BUG：钻石档不记账（2026-09-10 定位，`origin/qa` 上仍在）

**症状**：钻石档（`PriceType=0`，如 W1 `820501` 钻500 加速）买了以后全服限量不扣。
**根因**：2026-08-05 改造只做了一半 —— 「钻石档也建 gift + 客户端改走 Gift 路径」做了，
但下游**三处 `PriceType: 1` 过滤只放开了建 gift 那一处**：

| 位置 | 现状 | 后果 |
|---|---|---|
| `CreateFlashSaleGifts` ~272 | ✅ 已放开 | 钻石档有 gift |
| **`RemoveFlashSaleGifts` ~311** | `cfg is { PriceType: 1, PackId: > 0 }` | 换场不删钻石档 gift（不重建） |
| **`FlashSaleOnBuyGift` ~473** | `cfg is { PriceType: 1 } && cfg.PackId == cfgId` | 钻石档直接 `return`，**不记账** |

`473` 那个 `return` 在三件事**之前**（`TryDecrRemain` / `personalBought++` / `BIUserActivity.FlashSale`）。

**实际影响面（2026-09-10 逐条核实后的准确版，方向是相反的两个）**：

| 影响 | 实际 |
|---|---|
| **全服限量 `GlobalLimit=20` 不扣** | 🔴 **放松** —— 用户实测发现的 |
| 每人每场限购 | ✅ **没失效** —— **Gift 层 `Pack[20] BuyCount=1` 兜着**（九档全是 1） |
| **换场不重置** —— 钻石档 gift 不删不重建 ⇒ `purchaseNum` 不归零 | 🔴 **收紧**：「每场1次」退化成「整个活动期只能买1次」 |
| BI | 🟡 `ods_user_activity_result` 不记，但 `ods_user_asset` 的 `buy_gift`+`reason_sub_id`=Pack id 仍可查（拿不到场次维度） |

☠ **我一度把它说成「个人限购完全失效、可无限刷」，两处都错**：
①Gift 层 `BuyCount` 是第二道闸，别只看 FlashSale 层；
②买钻石档要付 500 钻，不是白拿 —— **报严重度先问「玩家实际付出了什么」**。
准确表述 = 「全服封顶失效 ⇒ ROI 3.20 的兑换位没有全服上限，危害在钻石经济侧」，不是紧急事故。

**BI 影响要说准**：只有 `ods_user_activity_result` 不记；**asset 流水仍可查**——
钻石走 Gift 扣费 ⇒ `reason_id='buy_gift'` + `reason_sub_id` = Pack id（W1 钻石档 = `211126`）。
但 `activity_step`/场次维度拿不到。

**修复**（两行，去掉 PriceType 限制即可）：
`311` → `cfg is { PackId: > 0 }`（顺带把 `iapPackIds` 这个已失真的变量名改掉）
`473` → `cfg is { PackId: > 0 } && cfg.PackId == cfgId`

**状态（2026-09-10）**：✅ **已改、已编译、已热更、已实测生效**；⏳ **未提交未推**，等程序过目。
顺带清了**四处过时/矛盾注释**，最坑的一条是 `CreateFlashSaleGifts` 文档注释写着
「钻石档不建 gift，继续走 FlashSaleBuyReq」—— 与它下面几行代码直接矛盾，正是它会让人去改错地方。

**修复后的验证证据（可复用的判据）**：换场日志从
`removed 8 IAP gifts for recreate` → **`removed 9 gifts for recreate`**（9 档全删全建）。
本地触发换场 = `GMSetServerTimeOffset` 跳进下一个场次（三场 UTC 02/10/18 点）。

### 🔍 诊断这个 BUG 的两个判据（可复用）
1. **日志里的「数字对不上」**：`FlashSale window changed, removed 8 IAP gifts for recreate`
   —— W1 有 **9** 档（1 钻石 + 8 直购），只删 8 个 ⇒ 钻石档没参与。
   **换场/批量操作的日志计数与配置档数对不上，就是有档位被过滤器漏掉了。**
2. **改造后必须 grep 同一个过滤条件的全部出现位置**：
   `git grep -n 'PriceType: 1' -- '*.cs'` 一次列出三处，逐处核「这次改造要不要同步放开」。
   本案就是只改一处、漏两处 —— **单点改造 + 多点过滤 = 漏改的经典形状**。

## 锚值速查（读自 `x3_pack_rate_compare.py` 内置锚表）

    1057 航海罗盘   500   ← 纯直购包 13017-13020 四档精确 1.00 个/$
    7002 异国美酒  1000   ← 三档恒 0.50 个/$
    1022 永生玫瑰   472   ← 玫瑰礼包族 ≈1.0 个/$
    1226 庆典钥匙   125   ← 1209 对位
    11004 1h加速    800
    2022 VIP点数    200   ← ⚠️ 历史沿用值，无纯直购包背书，但常占包价值 35-50%

## 相关
定稿方案与决策 → `KB\产出-数值设计\X3_周年庆\_块A_ID台账与决策记录.md` **D50**
落表脚本范式 → `KB\产出-数值设计\X3_周年庆\配置克隆脚本\`
[[reference_x3_roi_valuation]] · [[reference_x3_kb_tools_catalog]]（`x3_pack_dump.py`）

## 2026-09-22 · 提单粒度：一张单跨两天＝自动跑满 6 场，不用拆单

排周末两天抢购时纠结过「要不要一天一单」，结论是**一张单就够**：

- `ScheduleOffsets` / `Durations` 是**每日**偏移（相对当日 0 点）⇒ 一张 `09-26 00:00 ~ 09-27 23:59` 的单
  自动跑满 **2 天 × 3 场 = 6 场**，不需要每天一单。
- `ActvFlashSalePack.GlobalLimit` 的表头注释明写「全服限量（**单场**）」⇒ 6 场各自重置限量，
  跨天不累计。算总投放量要乘场次数：单场付费货架 76 份 × 3 场 × 天数 × 服数。
- W1 那次拆成两单（`09-11` 灰度10服 / `09-12` 放量86服）**是首发灰度策略，不是技术必需**；
  二次上线已有实跑数据（两天 $1.1k、无事故）就可以直接全量一单。

⇒ 判「要不要拆单」只看**灰度需要**，不看天数。（实例：单 `15004`，`101038`，94 服，2 天一单。）

## ☠ 第八坑：在线时开活动 = 空货架 +「距开抢」（10-14 万圣实机，!3678 修）
- `ActivityFlashSaleCondition.OnAddActivity` 只建空壳（curWindowIndex=-1、无货架）；场次和货架只在登录 / 重连 / 购买 / 换场定时器里由 `RefreshFlashSaleWindow` 填。活动开的那一刻在线的玩家（GM 开、或线上开场时在线）会一直空着，直到重连。
- 修法：`ActivityMeta.cs` 加活动处照猜酒杯补一句 `ScheduleFlashSaleLoginRefresh(true)`。本地临时绕过：重新登录。
- 货架是 FlashSale.prefab `Content/Bg1` 写死的夏日蓝木货架，不走 DK；ActvImg 只换底下的整屏底图。

## 2026-10-29 · 阶段奖（X3NEW-3733，分支 feature/bf-flashsale-stage-reward-20261029 @ba01c3c3624，未建 MR）
- 配置：`ActvFlashSale` 表尾（备注列之后）追加 `StageThresholds`/`StageRewardIds`（int[]，`|` 分隔，Reward 引用），两列空=不开；def 校验等长/严格递增/≤31 档（已领用 int32 位掩码）。测试值挂在 8208（万圣A）：3|6|10 → 302|2022|100，**上线前换黑五版**。
- 协议：`ActivityFlashSaleData.stageBoughtCount=12 / stageRewardClaimed=13`；`FlashSaleStageClaimReq/Ack`；MESSAGE_VERSION 2648→2649。
- 计数点在 `FlashSaleOnBuyGift` 的 PriceType 过滤**之前**（钻石档+直购档都算；上面「钻石档不记账」BUG 仍未修，本需求刻意没动它）。
- 结束补发：`ActivityFlashSaleCondition.ProcessActivityUnclaimedRewards` → `ProcessFlashSaleUnclaimedStageRewards`，范式照 BpFund，走 ActvOnline.MailID(101109)。
- 客户端：`UI/UIActvFlashSale.StageReward.cs`；prefab 无 `StageProgress` 时代码克隆货架格 Item1 临时拼装（贴底），节点契约写在该文件头注释。红点 `RedPointType.ActivityFlashSaleStage = 501301`（该枚举隐式值段各分支已撞号，新值一律显式）。
- 客户端离线编译法（不开 Unity）：读主仓 Unity 生成的 `client/GameMainLogic.csproj` → 生成 csc rsp（Compile 换成 worktree 路径、HintPath 相对路径补主仓前缀、ProjectReference 换 `Library/ScriptAssemblies/*.dll`、LangVersion 9）→ `dotnet <sdk>/Roslyn/bincore/csc.dll @rsp`。☠ df11 HEAD 本身有 5 个编译错：`UICardBookFestival.cs:262` 返回类型写成 `CFurnitureDecorate`（应为 `CFurnitureDecorateCfg`，来自 d7bc76947fa）。
