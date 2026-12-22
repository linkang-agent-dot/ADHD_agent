---
name: x3-config-library
description: X3 专属换皮知识库（config-library），含表参考字典+活动形式目录，X3换皮/配活动前先读
metadata: 
  node_type: memory
  type: reference
  originSessionId: 0f488380-f14d-4985-815b-177d4667fb0b
---

X3 节日换皮专属知识库位于 `C:\ADHD_agent\.cursor\x3-config-library\`（与 P2 的 `.cursor/config-library/` 平级，互不污染）。为待建的 **x3-reskin skill** 打的地基。

## 已建文件（2026-05-29）
- `table-reference.md` — X3 配置表参考字典：tsv 写入铁律 + tsv 7行表头结构 + 核心表速查(ActvOnline/Pack族/Reward/Rank/TimeCycle/皮肤族字段) + ID编码规则(Item_81xxx等/节日Pack ID段) + **9条必检清单**(MailID/Reward三铁律/累充隔离/MainBg/装饰3处Icon/TimeCycle TT限制/ScoreID=603/翻译同步) + 跨表ID联动
- `activity-forms.md` — X3 活动形式目录：51 组 Actv* 模块编目 + 节日装配模板 + **13种高适配换皮主力形式**(积分/酒馆/许愿池/许愿/双类转盘/兑换/合成/捐赠/拼图/航行/累登/拜访礼包/放置)各自的玩法/表/换皮可改项/历史实例
- `numerical-manual.md` — 换皮数值手册(礼包侧已建/养成线TODO)：以**「X3礼包投放整理」表**为锚。SheetID `1gOCYBTtnxUiviDNiGwIX1vMAGRgQIyv76Nmd7ngBDF0`(46页签/礼包总览4006行/1657礼包/道具表1728道具)。三层=道具表(钻石价值基准,填充不全)+类型统计+礼包总览(逐道具算ROI)。**ROI公式=礼包总钻石价值÷(售价USD×500)**；换皮铁律=ROI落模板同档区间(水手招募$49.99~$99.99档约17~19x)。礼包总览「奖励组ID」=配置 Reward.RewardID 连接键。**钻石↔美刀：1 USD=500钻石(官方兑换比例,用户确认；钻石充值页签 Pack 1001-1006 佐证)，美刀价值=钻石价值÷500，ROI本身即"美刀价值倍数"**

## 活动级数值真锚：尼罗道具循环白皮书（2026-06-18 配周卡换皮实证）
做开箱/转盘/周卡等**活动奖励数值**时，除 numerical-manual 的礼包钻石表外，更直接的活动级锚 = **`C:\ADHD_agent\KB\产出-数据分析\26尼罗河活动道具循环.html`**（X3开箱/转盘活动数值真锚，比夏日表细）。干净口径（与 numerical-manual 的 1USD=500钻 自洽）：
- **抽奖券/转盘券 = $0.25/张**（B线纯券包 20/$4.99…400/$99.99；=125钻）；累充附赠券按 **$0.50/张**（低ROI档）；"券面价$0.25"夏日/尼罗/世界杯三案一致。
- **宝石 = $0.002/个**（=1USD/500钻，与基准一致；A线 $99.99→50000宝石佐证）。
- **A线礼包范式 = 券+宝石+VIP经验**（ChainPack pack_type=11，ROI最高的投放结构；纯券=B线 pack_type=15，ROI偏低=直购券底）；A线全通 ROI≈2.25×=X3节日付费线基准。
- 兑换积分→兑换商店分层：基础(碎片/表情)200 / 中(装饰/家居)1200 / 高(历史皮肤/养成)1500 积分；兑换币≈$0.01/个。
- ⚠️**养成/加速类道具 X3 无逐项美金价**（礼包钻石表填充不全）；配奖池时价值主体用**券+宝石**（可精确算ROI），养成/加速当等值resource偏好坑。
- 实例：尼罗转盘 ActvLuckyWheel ContentID=1023，券=女王恩典卷(1128)单抽1张，奖池组319(10项权重1万)。周卡换皮方案见 [[x3]](monetization,WeeklyCard段) 的链路。

## 已建 ②（2026-07-09）
- `must-check.md` — **X3 克隆活动换皮正序自查清单**（三节日世界杯/夏日/深海 30+ 实战坑收编，按环节：配置克隆/i18n/美术DK/数值/部署/结算/分支协作）。**X3 换皮开工必过这份清单**；头号条目=c33/c44 展示道具残留（深海撞4次）。来源审计=`KB\换皮档案\X3\_X3三节日换皮全景与坑梳理_20260709.md`（含三节日克隆谱系表+知识库缺口清单）。

## 待建（x3-reskin skill 后续）
- `reskin-rules.md`（换皮操作规则）· `id-conventions.md` · `cases/`（换皮案例）——以 must-check.md 为地基，下次 X3 换皮实战时长出
- `numerical-manual.md` 的**养成线付费价值**部分（X3缺，X2有手册/P2有深度手册可参考；纯礼包换皮用不到，仅"换皮+深度调养成数值"才需要）
- SKILL.md：编排 S0-S12，调度 [[reference_x3_config]] 改tsv→[[reference_x3_i18n_workflow]]翻译→x3-media出图→jolt验证

## 理念
模板化换皮(copy-and-swap，最小diff)：找上一期最接近的活动形式整段复制，只换 ID/皮肤/文案/少量数值。
内容收编自 [[reference_x3_config]] [[reference_x3_score_activity]] [[reference_x3_reward_table_rules]] [[reference_x3_recharge_isolation]] [[reference_x3_timecycle]] [[reference_x3_pack_panel_rendering]] [[reference_x3_pack_tab_icon]] [[reference_x3_tsv_export_migration]] 等全集 + 实际 tsv 扫描。

## 🔒 `Pack__Pack.tsv` 列位权威表（2026-09-09 实测，终结 memory 里 5 处互相矛盾的记录）

**为什么要有这张表**：Pack 列位在 memory 里散落 5 处（`project_x3_worldcup_activity` 235/316/322、
`project_x3_deepsea_festival` 468/481），**有的用 0-idx 有的用 1-idx，没标基准**，
导致同一列出现「col13 / col14」两种写法；我 2026-09-09 又把 `[39]` 错记成「Pack 层限购」。
**以后查 Pack 列位只认这张表，别信各案子 memory 里的零散记法。**

### ☠ 前置：`Pack__Pack.tsv` 有 **92 行表头**
字段名行 = **第 92 行**（数据从第 93 行起）。前面 91 行是类型行 + 外键行 + 大段多行枚举注释
（`1=通用礼包` / `2=Vip` / `3=常规礼包` … 一个枚举一行）。
⇒ **按常规表习惯读第 5/6 行拿列名，会拿到枚举注释文本，全列错位。**
自动定位（别硬编码 92）：

    first = next(i for i,r in enumerate(rows) if r and r[0].isdigit())   # 首行数据
    names = rows[first-1]                                               # 字段名行

### 列位（**0-indexed**，即 python `c[i]` / awk `$(i+1)`）

| i | 字段名 | 说明 |
|---|---|---|
| 0 | `ID` | Pack ID（= 订单表 `ods_user_order.iap_id`） |
| 1 | `ID检查` | — |
| 2 | 列1 | 策划备注（**☠ 会是换皮残留的旧节日名，别拿它判归属**） |
| 6 | 列5 | **美元售价**（无字段名，策划备注列） |
| 7 | `Price` | **`PackPrice` 表的行号**，不是美元数（105=$4.99 / 111=$19.99 / 115=$99.99 / 116=$49.99） |
| 8 | `GemPrice` | 钻石价（免费礼包此列与 `[6]` 皆空 ⇒ 判定为免费礼包，链式礼包在用） |
| 9 | `PackType` | 礼包类型 |
| 10 | `UIType` | 用哪套 UI 界面 |
| 11 | `ContentID` | 绑定的活动 ID（如福箱锚点礼包 = `101031`） |
| 12 | `IsOn` | — |
| **13** | **`Content`** | **Reward 组**（旧 memory 写的「col14」是 1-idx 同一列） |
| 14-18 | `TriggerType`/`TriggerParameter`/`TriggerDelayType`/`TriggerDelayTime`/`TriggerExamine` | 触发链 |
| 19 | `TimeCycleID` | — |
| **20** | **`BuyCount`** | **限购**。⚠️**不是「总限购」而是「每周期」**：实测 `211116` 标 1 却全服 2.0 笔/人、`211109` 标 1 却每天可领一次 ⇒ 周期由投放侧决定。`0` = 不限购（锚点族 130063-067 全是 0）。**抢购场景此列不生效**，真限量在 `ActvFlashSalePack.GlobalLimit` |
| 21 | `PlayerLv` | — |
| 22 | `VipLv` | — |
| 23 | `Prepack` | 前置礼包。⚠️**连锁礼包的"连锁"不靠这列**（26周年连锁 211109-211121 此列全空），连锁关系在服务端 |
| 24 | `ColdTime` | — |
| 25 | `Head` | 队伍板 DK（世界杯竞猜用） |
| 26 | `HeadShowTime` | — |
| 27 | `Icon` | 图标 DK |
| 30/31 | `MainBg`/`BottomBg` | 背景 DK（子包 MainBg 在 ChainPack 里不显示，prefab 写死） |
| 35 | `Name` | 商城显示名（i18n 走 `TXT_Pack_Name_{packID}` 自动 key，不在本列） |
| 38 | `Tag` | 角标（☠填显示文字如 `400%`；10-13 抓到周年 130063-67/130079-83 及万圣克隆件把 Priority 值 849…845 填进来，界面角标显示「849」。锚点礼包[入场道具≈$5+2500钻+VIP/$4.99]全站统一 400%） |
| **39** | **`Priority`** | **优先级 —— 不是限购！**（值常见 845/999/1000，我 2026-09-09 误记成 Pack 层限购） |
| 40 | `UnionGiftCfg` | 商会赠礼 |

### 判「某个档到底有没有上线」= 查全服成交量，别看配置
配置在 Pack 表里 ≠ 玩家能买到。判据：

    SELECT iap_id, count(*) 笔, count(DISTINCT user_id) 买家, count(DISTINCT server_id) 服数
    FROM v1090.ods_user_order WHERE pay_status=1 (**int，别加引号**)
      AND partition_date>='<起>' AND iap_id IN (...) GROUP BY 1

**全服 0 笔 0 买家 = 没投放出去**（同族兄弟档有成交才说明不是"整个活动没开"）。
2026-09-09 实证两例：①限时抢购 W1 的 `211130/211131/211132/211133` 全零 ⇒ W1 抢购线上未部署；
②连锁礼包 `211120/211121` 全零，而同族 `211116`(51买家/34服)/`211118`(28买家/25服) 正常卖
⇒ 这一对**漏投放**，`211121` 挂的 75 把免费钥匙全服玩家都拿不到。

相关：[[reference_x3_flashsale_config]] · [[reference_x3_lucky_box_crafting]] ·
[[reference_x3_pack_open_mechanisms]] · [[reference_x3_datain_asset_query]]


## 🔒 `ActvExchange__ActvExchange.tsv` 列位速查（2026-09-22 实测）

兑换店/集市的货位都在这张表。

| 列 | 含义 |
|---|---|
| 0 | 行 ID（完全独立，不是活动号）|
| 1 | **活动ID = `ActvOnline` 的 ContentID**（☠ 不是 AO 编号）|
| 2 | 奖励类型 |
| 3 | 卖的道具ID |
| 5 | 道具数量 |
| 6 | **收的货币道具ID** |
| 7 | **货币数量（即售价）** |
| 8 | 兑换次数（界面上的「剩余次数」）|
| 9 | 排序 | 10 特惠商品 | 11 TXT_标签 | 12 刷新类型 | 13 折扣券 | 14/15 显示类型/参数 |

☠ **按活动找货位要用 col1（ContentID），不是 col0、更不是 AO 号**。
例：巡游集市 W4 的 AO 是 `101351`，要拿 `ContentID=1351` 去过滤 col1；拿 101351 或滤 col0 都是空结果。

## ☠ 同一个货位常在**多期**集市里各有一份，改一期不等于改完

2026-09-22 实例：周年庆典钥匙 `1226` ← 节日航海代币 `1202` ×200 / 次数50，
**一字不差地存在于三期**：行 `134811`(1348 W1凌霜) / `135010`(1350 W3柳柳) / `135109`(1351 W4海盗)。
⇒ 改货位前先用道具ID 扫全表，分清楚要改哪期；**已上线的期改了 = 改线上在售商品**，得先问。
（同族问题：[[feedback_fix_regression_on_all_branches]] 是跨分支副本，这条是**同一分支内的多期副本**。）

**换道具但要「等价值」的算法**（锁单位性价比，不是锁总量）：
`新售价 = 旧售价 × (新道具钻价 / 旧道具钻价)`，数量和次数不动。
钻价一律取 `x3_pack_rate_compare.py` 的 `UNIT`，**禁手搓锚**（[[reference_x3_roi_valuation]]）。
实例：钥匙`1226`=125钻、打捞铲`8501001`=100钻 ⇒ 200 × 100/125 = **160**，两边恒为 1.60 代币/钻。
⚠ 换完还要横比该道具在**其他货架**的单价；货币不同套则不冲突
（本例挖孔自家店活动 `8501` 用的是 `8501002`，跟 `1202` 不同套，故无冲突）。

- ☠**Pack.IsOn=0 的行导表时会被丢掉**：任何还引用它的地方（ActvOnline 第49列累充白名单 RechargePointPackWhitelist 等）导表报 `depend_keys: {ID} not existed` exit1。下架礼包=IsOn=0 **同时**摘掉所有引用（`grep -l <ID> gdconfig/tsv/*.tsv` 逐个清，备注文字不算）。2026-11-17 老虎机美酒 3791106 实证。
