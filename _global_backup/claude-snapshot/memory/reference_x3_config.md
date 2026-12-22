---
name: X3 配置知识库
description: X3项目道具ID规则、配置文件路径、节日Pack ID段、数据库asset_id格式对照
type: reference
originSessionId: 7f1d10e6-76c8-46b3-b30d-957a641cda96
modified: 2026-11-04T11:10:30.341Z
---
## ★让一个活动「不上线/不被触发」的正确做法（2026-07-28 马戏庆功宴实证）

**先破一个误区：把 TC 改成 0 ≠ 活动不会出现。**
`TimeController=0` 只意味着**不绑 TimeCycle、不会自动开启**——但活动仍然：
① 挂在 `ActvOnline.col38 活动组` 里 → **节日 HUD 面板照样显示入口**
② 会被按组批量部署的操作**顺手带上**（TC=0 的活动本来就是靠 iGame 人工部署的，配置层面拦不住部署这个动作）

> ⚠️ 尤其注意：**整个节日排期未定时，全部活动的 TC 本来就都是 0**（马戏节 19 个活动全是）。
> 这时用户说「把 TC 改成 0」多半是误以为 TC 非 0；实际要做的是下面三件。

**三件一起做才真的下线**：
| 处 | 改法 | 作用 |
|---|---|---|
| `col7 TimeController` | 保持/置 `0` | 不自动触发 |
| `col38 活动组` | **清空** | 节日面板不再显示入口；批量部署不会带上 |
| `col1 备注` | 加 `【本期不上线·勿部署】` 前缀 | 给 iGame 部署那步的人看——**这是配置层唯一能拦人工部署的手段** |

**不要删配置行**：内容配置（ActvScore 组/Reward 行等）原样保留，日后恢复只要把活动组填回去，不必重建；真删还容易踩别处引用。

🪤 **下线前必追引用链**（本案实证两处交圈）：
- `ItemObtain` 里有没有 **type=5（跳活动）指向这个 AO** → 有的话道具「+」会跳到一个开不出来的活动
- **规则/说明文案**里有没有提到这个活动名 → 活动不上线，文案就成了错误信息

## ★「每日充值任务」可纯配置（2026-08-24 agent实查，X3历史零先例，周年庆首用）
- **配方：ActvType=39**（每日航迹框架，先例AO 103901；UTC0自动日清零+未领奖自动邮件补发→**MailID必填**）+ `ActvKvkTask` 行（Group=ContentID、**PreTrace=1**=增量计数配合日清零）+ 充值 TaskType 三选一：**901 买{0}个{1}价位礼包**(推荐,Parameter1=PackPrice.Id,文案自动带$价)/900 充值积分(1分=$0.1,含钻石直购)/902 节日白名单积分(AO col49 圈包)。UI 复用 UIExpdTask 任务列表，换皮纯配置。
- ⚠️两条死路别走：ActvType5 累充表加每日维度（无 OnDayUpdate，必开发）；ActvType48 日常小榜当每日用（周期=全局常量4h改不了）。
- 完美形态（累充式档位条UI+逐行定制文案）=小开发：ActvKvkTask 加 CustomTaskText 列或新 TaskType903（服务端约5行）+新 prefab。完整依据（文件:行）见 `KB\产出-数值设计\X3_周年庆\_周年庆_配置任务书_v0.1.md` §六附录。

## X3 BI 打点机制 + UI曝光缺口（2026-06-27 查证）
- **打点框架=服务端** `client\Assets\Scripts\CSSharedHotfix\Game\Server~\BI\BIUserEvent.cs`：`BIUserEvent.Create(player,eventID,eventName,params)`→BI表`user_event`→数仓`v1090.ods_user_event`(列:event_id/event_name/event_paramter/user_id/server_id…)。**客户端UI不直接打点**,要打点须客户端通知服务端fire。
- **全词表≈50事件全是服务端玩法/经济**(升级/建造/create_gift/iap_pop/推币机/竞技场/约会/联盟/拜访/奇观/造船…)。**⚠️零UI曝光打点**:无HUD打开、无活动面板打开、无界面曝光事件→**任何功能的「界面触达率」都无法从数仓测**(没有"打开了哪个界面"的数据),不只竞猜。
- **竞猜零打点**:UIActvWorldCupGuess.cs无上报、全库无竞猜BIUserEvent(连买包都没)。竞猜数仓唯一痕迹=付费订单`ods_user_order.iap_id LIKE '894%'` + 抽奖券`ods_user_asset Item_1146`(混合)。要触达率/漏斗须程序加点(`wc_guess_open`曝光+`wc_guess_pick`选择,或做通用活动曝光点)。

## 道具 Item ID 规则

| 品类 | Item ID 格式 | 示例 |
|------|-------------|------|
| 岛屿皮肤（永久/限时） | `Item_81xxx` | 81001=南瓜灯岬永久，81051=柔情海湾永久，81151=金字塔之城永久 |
| 英雄晋升皮肤 | `Item_530xxxx` | 5301501=甜心咖啡师·海泽尔(26情人节)，530202=红绸剑姬·阿米娜(26春节) |
| 家具（摆件/地毯） | `Item_151xxx` | 151059-151061=26情人节家具，151057-151058=26尼罗家具 |
| 主城装饰三件套（地板/墙纸/横梁） | `Item_152xxx` | 152027-152029=26春节新春典藏，152024-152026=25圣诞庆典 |
| 纪念卡 | `Item_180xxx` | 180077=我对你的誓言(26情人节)，180078=新春特辑(26春节)，180076=尼罗回响(26尼罗) |

## 数据库 asset_id 格式对照

| 前缀 | 对应品类 |
|------|---------|
| `Item_XXXXX` | 通用道具（家具/皮肤兑换券/节日道具等） |
| `FurnitureDecorateSkinID_XXXX` | 主城装饰三件套（ID 1001001-3001013）+ 雕像皮肤（ID 1000-1009） |
| `ShipSkin_XXXX` | 航迹皮肤 |
| `SoldierID_XXXX` | 兵种皮肤 |
| `HospitalSoldierID_XXXX` | 医院兵种皮肤 |
| `PlayerTech_XXXX` | 科技树 |

> 注意：岛屿皮肤在数据库中是 `Item_81xxx`，不是 `FurnitureDecorateSkinID_` 格式。

## 配置文件路径

**仓库根目录**：`C:\x3\gdconfig\`（remote: `https://git.tap4fun.com/x3/gdconfig`）
**配置真源**：`C:\x3\gdconfig\tsv\`（导入只认 tsv，命名 `{文件名}__{Sheet}.tsv`）。**改 tsv 不碰 xlsx**，详见 [[reference_x3_tsv_export_migration]]。

> ⚠️ `C:\x3\gdconfig\data\*.xlsx` 仅历史备份（下周删），`C:\X3\`、`C:\x3dev\` 是更早的弃用目录——**导入/改表都不找这些，全部走 `tsv\`**。

下表是「哪个表定义什么」（业务逻辑），改时对应 `tsv/{文件名}__{Sheet}.tsv`：

| 品类 | 表 | 说明 |
|------|------|------|
| 岛屿皮肤定义 | `Skin` | SkinType=1=岛屿皮肤，SkinType=2=航迹皮肤 |
| 主城装饰三件套 | `FurnitureSkin` | Type=1地板/2墙纸/3门；春节三件套ID：1001012/2001017/3001013 |
| 英雄晋升皮肤礼包 | `PackHeroPromotion` | 直接用Pack ID作为配置ID（如210716） |
| 纪念卡 | `MemorialCard` | PropertyGroup=1011情人节系，1010春节系 |
| 礼包 | `Pack` | 多 sheet：Pack/ChainPack/PackTypeInfo 等 |
| 排行榜奖励 | `Rank` | 各 Actv 排行榜挂这里 |

## ★Pack 奖励内容机制（查/clone 礼包必懂，2026-06-17 世界杯开箱礼包实证）
**Pack 行 col13 `Content` = `Reward` 表 col1=同值的掉落包 ID**（不是独立内容表）。例：Pack 210602 → Reward 表所有 col1=210602 的行 = 该礼包发的道具(券×20+钻×2500+VIP×25)。col11 `ContentID` 另有用途、常空。
- **clone 礼包铁律**：复制 Pack 行**必须同时 clone Reward 表对应掉落包**（按需换券/道具 ItemID），否则礼包内容空。世界杯开箱礼包=clone 尼罗 210601-615 的 Pack 行 + 各自 Reward 掉落包(券1128→1146)，Pack.Content 与 Reward.col1 同步 +400。
- 连锁礼包：`ChainPack.PackList`=`|`分隔的 Pack ID 序列；活动靠 `ActvOnline.col31 ChainPackID` 挂某个 ChainPack。锚点礼包=独立 `PackType=15` Pack，`TimeCycleID` 绑售卖窗口(6001="礼包-永久"通用)。

## ★活动 ID 分配规律（每次节日「开发配置需求」必用，2026-06-18 深海节实证）
- **ActvOnline ID = 100000 + ContentID**（铁律，例外仅 酒馆Type7=`100717xx`序列、拜访Type56=`1056xx`序列）。例：BP CID2240→AO102240、累充597→100597、转盘1023→101023、大富翁2801→102801。所以只需分配新 **ContentID**，AO 自动派生。
- **权威交叉源 = `ActvOnline__ActvOnline.tsv`**（col0=AO_ID / col4=ContentID / col5=ActvType / col7=TimeController）。按 ActvType 分组取该型 ContentID max+1 = 新 CID（节日款常走偶数序列，如累充593/594.../597→598、BP2236/2238/2240→2242）。**禁止只看内容表裸 max**：兑换 ActvExchange、酒馆 ActvScore 等表有双 ID 体系(2100xx 行 vs ContentID)，会算错。
- **复用源=拷贝模板，一律分配新 ID**（夏日/世界杯惯例），不原位改旧节日；唯一例外=大富翁 ActvVoyage(Type28，全表唯一系统)复用 2801 原位改。
- 各型内容表(ID=ContentID直接对应)：转盘`ActvLuckyWheel`、BP`ActvBattlePass__BattlePass`(注:此表PK是11xx,与AO的CID 22xx不同源,落地另查)、拜访`ActvVisitPack`、许愿池`ActvWishingPool`、大富翁`ActvVoyage`。
- **TimeCycle**：节日段 1800-1832 当前用到 1829，1830-1832 空闲；大富翁复用现成 2702(TT=4 海域开放第13天)。**Pack 块**：2106xx/2109xx(917-921)/2110xx(至211015)已占，深海起 211016+。**ActvGroup** max=139→新140。**RankCfg** 节日段 max=185→新186(RankType=12)。
- 落地前必扫 tsv 防撞(无半成品才动手)；深海分配总表见 GSheet「深海节-开发配置需求」页签。

## 节日礼包 Pack ID 段

| 节日 | Pack ID 范围 | ChainID | 时间 | 备注 |
|------|------------|---------|------|------|
| 女武神凭证 | 210000-210006 | — | — | BP凭证礼包（免费/钻石/$4.99~$99.99），PackType=3 |
| 骑士的荣光 | 210101-210118 | — | — | A线连锁(11)+锚点(15)+家具(1) |
| 修女/维奥莱特 | 210201-210214 | — | — | A线连锁(11)+锚点(15)+觉醒(1)+常驻(15) |
| 凛冬补给战 | 210301-210315 | — | — | A线连锁(11)+锚点(15) |
| 圣诞庆典 | 210401-210417 | — | — | A线连锁(11)+锚点(15)+家具(1)+装潢(16) |
| 26元旦 | 210501-210519 | — | — | A线连锁(11)+锚点(15)+卡蜜拉皮肤(1)+食谱(1)+常驻(15) |
| 26尼罗之辉 | 210601-210617 | — | 2026-01-19～ | A线连锁(11)+锚点(15)+家具(1)+主城(16) |
| 　└ 圣甲虫返场商店 | 210619-210629 | — | — | 尼罗子模块：返场连锁(11)+返场锚点(15)，圣甲虫碎片(Item 1131)兑换 |
| 26情人节 | 210701-210718 | 484 | 2026-01-29～ | A线连锁(11)+锚点(15)+晋升皮肤(1)+家具(16)+常驻(15) |
| 26新春特辑 | 210801-210816 | 485 | 2026-02-16～03-02 | A线连锁(11)+锚点(15)+装潢(16) |
| 26黑五特惠(3735) | **3735001-3735009（段外）** | 950/951/952 | 2026-11-25～12-01 | 三期(海妖/英雄/船只)×三档 PackType=11 链式；Reward 组 826735~826743（行 16135000~16135041）、AO 106150~152。**按 Jira 号 X3NEW-3735 取号，不在 21xxxx 节日段**；2026-11-04 审查 gate-config-009 发现，已查 dev/dev_festival/dev_festival_11/qa/master 无撞号，leader 裁定不改号只登记。入口 `KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\3735黑五特惠_20261104\README.md` |

### 26情人节各Pack说明
| Pack ID | 名称 | 价格 | PackType |
|---------|------|------|---------|
| 210701-210711 | A线特惠连锁 | 阶梯 | 11 |
| 210712-210715 | B线锚点 | 阶梯 | 15 |
| 210716 | 晋升皮肤礼包（甜心咖啡师·海泽尔） | $49.99 | 1 |
| 210717 | 家具礼包 | $99.99 | 16 |
| 210718 | 皮肤锚点常驻 | $49.99 | 15 |

### 26春节各Pack说明
| Pack ID | 名称 | 价格 | PackType |
|---------|------|------|---------|
| 210801-210811 | A线特惠连锁 | 阶梯 | 11 |
| 210812-210815 | B线锚点 | 阶梯 | 15 |
| 210816 | 主城皮肤礼包（新春典藏三件套） | $99.99 | 16 |

## 新建可发放道具 + 道具图标DK机制(2026-06-15 世界杯券实战)
- **建新道具**：克隆一个结构相近的现成 item 整行(如代币类1134)，改 col0=ID/col1=名/col3=描述/图标列，**清空 col10(ItemObtain 活动绑定)** 否则带着原道具的活动引用。Item 表 col20=主图标DK、col23=底框DK(如DK_Bg_CM_Item4)、col28=堆叠上限。
- **道具图标走 Path_Item.asset**(不是Path_Activity)：两段(m_Keys列表 + key/objPath对)同序追加，**objPath直写png路径、不用GUID**。item 表 col20 填这个 DK 名。
- **i18n**：客户端读 TXT_Item_Name_{ID}/TXT_Item_Desc_{ID}。⚠️Name 常在**多key合并行**(col0=`TXT_..._A|TXT_Item_Name_{ID}|TXT_Pack_...`)——别动合并行，**新建独立行** col0=TXT_Item_Name_{新ID}、col1=AI、col3起各语言列。Desc 多是独立行可克隆。
- **坑**：上一会话口头说"已建item1146+图标+DK导表成功"全是假的，分支上 Item 表压根没有——**别信交接里"已完成"的说法，落地前 grep 真表确认**(`^ID\t` + 按名搜)。

## ActvExchange 折扣标签游离引号→导表吞行 bug(2026-06-29 深海集市1341实战·复发)
- **症状**:某兑换活动游戏内只显示**第1个**兑换项,其余全消失(深海珍宝集市AO101341 ContentID1341 只剩月心珍珠)。
- **根因**:ActvExchange 折扣标签列(末列附近)历史遗留游离引号 `"<size=40>83%</size>`(**只开不闭**)。导表走 **csv 引号语义**(非纯tab切分),未闭合引号把后续物理行全吞成一个多行cell→该活动只剩首行。**全表这种引号是偶数时两两配对侥幸正常,落到全文件最后一个(无配对)就炸**。同坑2026-06前1340踩过(memory [[x3]]深海festival)。
- **诊断法(可复用·定位被吞活动)**:对 tsv 同时跑 `csv.reader(delimiter='\t')` 和 纯 `line.split('\t')`,**逐 ContentID 比对行数**;`csv != tab` 的那个 CID 就是被引号吞了的。再 `txt.count('"')` 奇数=有未闭合。
- **修**:删该行游离引号(`\t"<size=40>X%</size>` → `\t<size=40>X%</size>`,标签无分隔符不需引号)→重验 csv==tab 全表一致(注意CID=`1`是表头类型说明多行注释、本来就csv≠tab,忽略)。**只删炸的那一个即可**(改全表引号会动~20个老活动·脆弱配对·非必要别碰)。
- 改在隔离 worktree(主仓有别人活跃worktree时X3隔离闸门会拦)。

## 改tsv禁止裸"\t".join(r)+"\n".join(rows)重写全表——多行cell字段会被写坏（2026-07-21 实证，ActvOnline表事故）
- **现象**：自写`set_field`/`append_rows`脚本用`csv.reader`读（安全,能正确还原带内嵌\n的多行cell为一个逻辑行）→ 但写回用裸`"\t".join(r)`拼字符串+`"\n".join(rows)`落盘（不安全,没做CSV转义/quoting）。若表里有字段本身含`\n`（如ActvOnline的某些说明/描述列是历史遗留多行cell），裸join会把该字段内的`\n`当成新行边界写出去，物理行数暴涨、后续行全部错位。故障现象=ExportTable报`could not convert string to float: '3=<乱码>'`这种看似无关的类型转换错误，plus用Python读`rows[4]`(header)算出`width=1`——本质是文件被打散成碎行。
- **判据**：改完用`git diff --stat`看是不是只有预期的少量行变化(±1/±2)；如果一个只改1个字段的操作显示"大段重写/行数暴涨"，说明写回逻辑把整表打散重排了，先别提交，回滚重查。
- **修复/预防**：
  1. **改单个已存在字段** → 用`x3-config-export`skill的`tsv_edit.py set`(逐行断言替换，天然只动目标行不重排全表)，别自己写reader+writer。
  2. **纯追加新行** → 只读全文件raw text，assert以`\n`结尾，直接把新行字符串拼在末尾写回；**绝不要把已有rows`csv.reader`出来再`"\t".join`写回**——哪怕只改一行也可能因为别的行含多行cell而写坏全表。
  3. 判"这张表是否有多行cell雷"：`open(path,encoding='utf-8').readlines()`数出的物理行数 vs `csv.reader`数出的逻辑行数，两者不等=表里有雷，任何"重写全表"式的脚本都不能碰它。
- 关联：已有的`CLAUDE.md「操作前防线：写配置表前先追完整引用链」`/`reference_x3_config`记过"awk/grep按物理行读多行cell会错"，但没记过"写回同样会坏"——这条补上"读安全≠写安全"这半句。

## 同构克隆副本：改一份 ≠ 改全部，且表级 git log 看不出来（2026-08-27 周年庆大富翁实战）

一个玩法被克隆成 N 个主题后，各主题在同一张表里用**不同的组号段**并存。
此时「回调数值」只改基准那份，其余副本**静默留在旧值**——
`git log -- <该表>` 只会显示那一次回调提交，**不会提示还有几份同构副本没跟上**。

实战：马戏大富翁 08-25 回调（事件组 207-214），周年庆四主题
（凌霜223-230 / 赛米拉239-246 / 柳柳247-254 / 海盗255-262）是**回调前**克隆的，
一格都没跟上：钻石岛 500 vs 马戏 150、代币 1500 vs 400，高 3.3~3.75 倍，
一直到用户看实机才发现——而且用户当时的判断也是错的（以为「代币砍了只有钻石没砍」，
实际是**一格都没砍**）。

**判据（动任何玩法数值前先问一句）**：这套配置在全表有几份同构副本？
按「组ID → 主题」反查（如 `ActvVoyage.IslandGroup` → `ActvVoyageIsland.EventGroupID`），
把所有副本列出来再决定改哪些。

**对齐工具**：`KB\方法论\tools\x3_clone_group_align.py`
（逐行对位刷值 + 按 index/type/道具ID/权重四项断言防错位，默认 dry-run）。

### 周卡（ActvWeeklyCard）配置链 + 备注列不可信（2026-09-07 实操）
**链**：`AO(ActvType70).ContentID` → `ActvWeeklyCard`(ClaimDays/DailyPickCount/池位数) →
`ActvWeeklyCardTier`(每档一行：[3]Pack 购买包 / [4]BuyReward 购买立即奖 / [5]UnlockTierIds 打包档 / [6]PoolRewards 每日自选池 10 个 RewardID)。
- 周年 61002 = AO 109102(W2)；马戏 61001 = AO 109101。两者池子完全分开（61001→826311-340，61002→826341-370）。
- T4 是打包档：自己无池，靠 `UnlockTierIds` 同时解锁 T1+T2+T3 三池 ⇒ **每日可选次数是 4×3**，算满取量要乘 3 档之和。

☠ **Reward 表的备注列是换皮残留、不可信**：周年 61002 的池子 826341-826370 备注全写着
「26马戏节-周卡奖池…CID=61001」——照它定位会改错节日。**认 `ActvWeeklyCardTier.PoolRewards` 的实际引用，别认备注**。
☠ **Reward 表 col0=seq、col1=RewardID**：`tsv_edit.py show/set --id` 匹配的是 **col0**，
拿 RewardID 当 --id 传会静默返回空（不报错）。先 `awk -F'\t' '$2=="<RewardID>"'` 拿到 col0 再改。

☠ **自选池的道具必须跟档位同步放大**才进得了每日 top4，"平档给一个"＝白配（详见 [[reference_x3_roi_valuation]] §十八）。

## 「星光集结」= ActvBpFund 通行证（ActvType 82，跨服）——找付费轨往这查

2026-09-08 为「凌霜表情放弹珠通行证」摸出来的链路，X3 里**这类三档通行证不在 BattlePassScore 表**：

```
ActvOnline (ActvType=82)  例: 108201 马戏节 / 108202 周年W2(挂弹珠) / 108203 周年W4(挂寻宝)
   └ col4 ContentID  →  ActvBpFund__ActvBpFund.tsv
        col2 Pack     = 付费档一|付费档二 两档通行证礼包id
        col3 Group    → ActvBpFundReward.Group       ← 40 级的 免费/付费一($9.99)/付费二($19.99) 三轨
        col4 Group    → ActvBpFundServerReward.RewardGroup  ← 全服购买人数阈值解锁的「集结」奖励
        col5          = ActvScoreTask id 列表（积分获取方式）
ActvBpFundReward 列: col0 ID / col1 Group / col2 Level / col3 Count /
        col4 FreeReward / col5 Purchase1Reward($9.99) / col6 Purchase2Reward($19.99) / col7 UpgradePrice
```
- **「$19.99 档第一档」= 该 Group 里 `Level==1` 那行的 `col6`**（本案 组8203 → 行820301 → Reward 组 82033014）。
- ⚠️ **每期一个独立 Group**：周年 W2=8203 / W4=8204，改一期不会串到另一期（配之前先按 ContentID 确认）。
- ☠ `ActvBpFundReward` 的主键是 **col1 Group**，不是 col0 —— 按 col0 找 8203 会一无所获。

## ☠ 用 awk 查 tsv 列：表头 `[N]列名` 是 0-indexed，awk 是 1-indexed，要 +1（2026-09-08 实证）

各表第 6 行是列名行，我习惯用 `awk '{for(i=1;i<=NF;i++) printf "[%d]%s ", i-1, $i}'` 打印，
**它打的 `[N]` 是 0-indexed**（为了跟代码/文档口径一致）。回头取值时若直接 `$N` 就差了一列。

实证：`ActvExchange__ActvExchange.tsv` 表头显示 `[11]TXT_标签`，我用 `$11` 取 → 拿到的是
`[10]特惠商品`（全空）⇒ 误判「整个珍宝集市一个角标都没配」。正确是 `$12`，实际两期都填了「专属」，
真问题在 i18n key 只建了期1。**差一列就把结论从「没配」翻成「配了但没生效」，方向完全不同。**

⇒ 取值前先自查一次：拿一个**已知有值**的列/行对一下，对不上就是差了一列。
（同类坑：`Reward__Reward.tsv` 的 itemid 在 0-idx `[3]`、count 在 `[5]`，见 [[reference_x3_kb_tools_catalog]]。）

## 判「两个 MR 有没有冲突」：分清「互相冲突」和「与目标分支冲突」（2026-09-09）

GitLab MR 的 `has_conflicts` / 界面上那个 ⚠️ 是指**与 target 分支**冲突，**不是跟另一个 MR 冲**。
判两个 MR 互相冲不冲，看**改动文件有没有交集**：
```bash
b1=$(git merge-base origin/<br1> origin/qa); b2=$(git merge-base origin/<br2> origin/qa)
comm -12 <(git diff --name-only $b1..origin/<br1>|sort) <(git diff --name-only $b2..origin/<br2>|sort)
```
实证：!644(改 `ActvOnline`) 与 !645(改 `i18n/Text`) **零交集、互不影响**，但 !644 自己
`conflicts=True`——因为它落后 qa 2 个提交，qa 那边 `d57e9f57` 把 `100604` 拆成了四期
(100604+100621/622/623)，双方**撞在同一行 100604** 上。
⚠️ 这种「对方把一行拆成多行」的冲突，**光解冲突不够**：原本只改 100604 的白名单，
拆期后大概率要同步补到新增的 100621/622/623，否则新期次缺配。

## 礼包配置速记（2026-09-14 挖孔礼包案实证）
- **Pack.GuildGift（联盟礼物）按价位档填**：$0.99~2.99→201、$3.99~7.99→202、$9.99~14.99→203、$17.99~29.99→204、$39.99~99.99→205（`UnionGift__UnionGiftCfg` 201-205，无 206）。全表统计众数一致，别照抄模板行。
- **活动窗内直售礼包三件套**：Pack（PackType=30，ContentID=活动 ContentID，TimeCycleID 6001 礼包-永久）+ Reward 组 + ItemObtain（ObtainType=10，Value=PackID）→ Item.ObtainID 指过去；道具不足时 `UIHelper.ShowItemObtain` 自动弹它。链式礼包 PackType=11 挂 ChainPack.PackList，ActvOnline.ChainPackID 指链包组；成就礼包 PackType=26 挂 AchievePack（Target=ContentID，TriggerType 14/TriggerParameter=活动ID）。
- **P2 礼包原值查法**（本机 P2 配置仓 `C:/Users/linkang/gdconfig`）：`activity_package.tsv`(id→A_INT_iap) → `iap_config.tsv`(价位/解锁/限购场景) → `iap_template.tsv`(A_INT_config_id 关联：A_FLT_price、A_MAP_limit、各 *_items 内容、all_value)。
- **AchievePack 解锁类型只有 3 这一个槽位**（`ACHIEVE_PACK_UNLOCK_TYPE_VOYAGE_LAP`），语义按活动分流：大富翁=圈数、挖孔=通关关卡（服务端 `CheckAchievementPackUnlockByDigKeys`）。新活动接成就礼包别发明新 UnlockType，先看服务端认哪个值；同一活动只能有一组 IsOn=1 的 AchievePack（TriggerParameter=活动ID）。

## 2026-09-22 · 改「全服累计」类门槛前，先反查这组还被哪个服组用着

**事故形状**（周年庆实例，详见 KB 台账 `_块A_ID台账与决策记录.md` D70）：
为一个 **12 服**的小服组把星光集结全服轨 `ActvBpFundServerReward.BuyCountCondition`
从 `1/10/50/…/700` 降到 `1/5/10/…/100`，一次改了三组 `8202`/`8205`/`8206`。
但 `8206` 是**另一个 94 服组**要用的那一期 —— 照这个新门槛开，94 服会在头一两天打满顶档、全服奖励提前发爆。

☠ **「iGame 上这个 cfg 零单」不能当作「没人用」**：零单只说明**还没提**，不说明**不会提**（`108203` 当时就是零单，但它是下周要开的）。

✅ **改前必查的引用链**（任何「全服累计 / 全服人数」类门槛同理）：

    RewardGroup(8206) → ActvBpFund(820003) → ActvOnline(108203) → iGame 单的服列表 → 该服组规模/DAU

四步走完才知道这组服务谁。**门槛数值是跟服组规模绑定的**，同一份配置在 12 服和 94 服上完全是两个东西。

⚠️ 同类字段：`ActvBpFundServerReward.BuyCountCondition`（全服购买**人数**，Center 的 `CrossServerActivityBpFundMeta` 维护）、
`Rank__RankCfg.RankCondition`（入榜门槛，94 服时福箱榜 100 名额只坐满 54 人）、`MaxRankSize`。
改榜类字段前还要先扫 `RankID` 被几个活动共用（见 [[reference_x3_rank_config_chain]]）。

**另一半**：改完要看**三个分支都改了没**。本例只有 `!2600`(→dev_festival) 合了，
`!2601`(→dev) / `!2603`(→master) 还开着 ⇒ dev/master 上仍是旧门槛，从那边拉分支会看到旧值
（同 [[feedback_fix_regression_on_all_branches]]：只处理一份副本＝预约重演）。

## PlayerTitle（头衔/铭牌）i18n 两键必齐（2026-10-19 万圣 !3967 实证）
- 每个 PlayerTitle 行要有 `TXT_PlayerTitle_Name_<ID>` **和** `TXT_PlayerTitle_ObtainDesc_<ID>` 两个 Text 键。缺 ObtainDesc 不报错：客户端 `CheckAndConvertCfgTxtToEmpty` 把它转成空，铭牌获取提示（UIPlayerSkin / UIHelper.Wonder）就显示空白。
- 加新铭牌时 Name 键容易抄错别的行（万圣 114/115 抄成了「鎏金纪年/盛宴礼服」）。正确译文可以直接取对应头衔道具 `TXT_Item_Name_<道具>`，去掉「（头衔）/(Title)」后缀；先拿同批另一行反推一次，确认和现有 Name 一致再用。
- PlayerTitle 第 5 列「获取方式」是 ObtainDesc 的中文源，要写真实发放的榜（比如月蚀冠是弹弹乐榜 2032，不是福箱榜）。

## 2026-10-26 万圣审查修复实证的三条
- **Text 表 key 只认第 1 列**（`gdconfig/Tools/table_exporter/gen_i18n.py`：`keys = col_values(rows, 0)` 再 `split('|')`），第 3 列「Key」不参与导出。新文案能复用现成译文时，把新 key 用 `|` 追加到那行第 1 列即可（合并键），不用新写译文；同一个 key 只能出现在一行，挪 key 要从原行摘掉。
- **GroupSchedule**：DurationType 1 = 子活动结束时间 = 宿主开始+StartTime+Duration，可以长过宿主；2 = 随宿主结束。子活动在**宿主建实例时**（`ServerActivityBasicMeta.CreateGroupActivityIds`）按当时配置生成，宿主已建实例后再改 schedule 不生效。
- **Pack.Price 档位号**：105=$4.99，107=$9.99，111=$19.99，116=$49.99，115=$99.99（116 和 115 不是按价格升序，别凭号大小猜价）。

## ☠免费档礼包配了 UnionGiftCfg = 领免费也给全盟发「XX购买」礼物（2026-11-24 AI-45364）
- 代码：`GiftMeta.cs` 领取路径只判 `cfg.GuildGift>0` 就 `SendUnionGift`，不分免费/付费，giftType 固定 `UnionGiftType.Buy` → 公会礼物显示「purchased by」，玩家误以为被扣费。
- 当时 PackPrice 为空的 960 个包里有 17 个配了：208551~208558（挖孔连锁免费档，201）、920131~920138（万圣猜酒杯免费档，201）、**210927 回忆卡阶梯免费档配 204（稀有档 17.99~29.99，`UnionSecretary.RARE_UNION_GIFT_MIN_CFG_ID`）= 白送全盟高档礼物**。
- 根因：从付费档克隆免费档时把 UnionGiftCfg 一起带过来了。审查/换皮克隆免费档时：免费档 UnionGiftCfg 必须为 0；彻底防线=代码免费路径跳过 SendUnionGift（待用户定）。
- 11-24 已修 master !6163（ad346caf334，17 行清 0；本地 ExportTable exit0）；dev/df 未同步。客户端 `UIHelper.Pay.cs`/`MechaStaircasePackUnit.cs` 按 GuildGift 在礼包奖励里显示公会礼物 ⇒ 热更后免费档界面仍显示公会礼物，需随 DLC 消失。线上配置热更我无权限，合 master 后由 Maintainer/程序做。

## ☠活动加开启前置条件（11-26 钓鱼前置方案总结）
- `ActvGroupSchedule` 跟着主活动自动开的子活动（如钓鱼拼图 10072111）**不继承主活动的 OpenReq**，要在子活动上加同一个条件，否则入口照样出现，子活动发的道具也不会被主活动的 ItemRecycle 回收。
- 已在跑的活动只能用 `OpenReq`：它只在进 activityDict 那一刻判一次（服务端 ActivityMeta.cs:2876）。`RequireFunction`/`FinshTask` 这类列每次登录都会重算，可能把已付费玩家整个活动藏掉。
- 条件满足后，只有升级和功能解锁会即时出现，其余要等重登或重连。详见 `KB\产出-数值设计\X3_11月黑五节日\钓鱼优化开发_20261105\钓鱼前置_方案_20261126.md`。
