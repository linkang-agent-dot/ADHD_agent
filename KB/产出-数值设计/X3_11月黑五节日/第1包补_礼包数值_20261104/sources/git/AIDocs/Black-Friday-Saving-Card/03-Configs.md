# 黑五省省卡 · 配置

> 已落表（2026-11-03，主工作区 `dev_festival`；最早在 worktree 分支 `claude/p2-black-friday-card-logic-1b02b2` 落过一版，移植时改了 Reward A 列号、图标与确认文案，以本文为准）。所有配置在 `gdconfig/tsv/*.tsv`，本地导表三步（`ExportTable.py` → `GenCSharp.py` → `copy_numeric_files.py`）已跑通。
> 礼包内容与阶段奖励按 26黑五节锚点礼包同价位内容定量，2026-11-03 用户确认按此版。

## 1. 表清单

端归属取 tsv 第一行（域标记）首列：`cs`=双端、`c`=仅客户端。

| 表 | 端归属 | 本功能使用点 | 关键字段 | 其他依赖方 |
|---|---|---|---|---|
| `ActvOnline`（`ActvOnline__ActvOnline.tsv`） | cs | 活动壳；服务端 `ActivityMeta.AddNewActivityIds` 读 `ActivityBoundPacks` 建礼包；客户端 `ActivityMeta.GetActivityUIType` 读 `UIOverride` | `ActvType` `ContentID` `ActivityBoundPacks` `ItemRecycle` `UIOverride` `MailID` `GroupId` | 全部活动 |
| `ActvTask`（`ActvTask__ActvTask.tsv`） | cs | `ActivityTaskCondition` 按 `ContentID` 建阶段任务 | `ContentID` `TaskType` `Count` `Parameter1` `PreTrace` `Reward` | 全部任务模板类活动 |
| `TaskType`（`TaskType__TaskType.tsv`） | cs | 导表生成 `TaskType.cs` / `EventTaskType` | `ID` `EnumName` `EventTxt` `EventTxt2` | 全部任务系统 |
| `Pack`（`Pack__Pack.tsv`） | cs | 卡 + 4 礼包；`GiftMeta.CheckCanBuyGift` / `UIBtnPurchase` | `Price` `PackType` `Content` `BuyCount` `Allowance` `TimeCycleID` | 全部礼包 |
| `PackAllowance`（`PackAllowance__PackAllowance.tsv`） | cs | `GetExpectedPackPrice`、`CheckCanUseDiscount`、`UIBtnPurchase.Refresh` | `Item` `Price` `Tag` `Discount` | 超值月卡 `30001`（行 `100`） |
| `PackPrice`（`Pack__PackPrice.tsv`） | cs | 原价 / 折扣价档位，只引用不新增 | `Dollar` `Points` | 全部付费礼包 |
| `Item`（`Item__Item.tsv`） | cs | 折扣券道具 | `Type` `UseType` `DK_Icon` | — |
| `Reward`（`Reward__Reward.tsv`） | cs | 卡与礼包内容、阶段奖励 | `RewardID` `ItemID` `MinNum` | 全部发奖 |
| `RuleTips`（`RuleTips__RuleTips.tsv`） | c | `ActvOnline.ActvRule` 规则说明 | 标题 / 内容 | — |
| `Text`（`i18n/Text__Text.tsv`） | — | 全部 `TXT_` / `Text_` 文本 | 16 语种 | 全部 |

## 2. 已落的行

### 2.1 Item `1277` 黑五省省券

克隆 `999998`（超值月卡半价券）：`Type=9`、不填 `SubType`、`UseType=0`（不可主动使用）、清空 `UseEffect` / `UseParameter` / `ItemLife`（失效走活动回收，见 2.4）。`DK_Icon` = `DK_icon_global_bf_coupon`（新图，黑底金纹票券 + 金色新月星徽，无折扣数字）。

新图标：gpt 透明底直出 4 个变体 × 2 张（prompt 在 `icon/prompt_*.txt`；仓库只留选中的 `icon/bf_coupon_A2_raw.png`，其余候选未提交），选 A2，缩到 256×256 后 pngquant 压缩（71KB → 23KB，同系列黑五图标 29~99KB），落 `client/Assets/Res/UI/Spirits/ItemIcons/New/icon_global_bf_coupon.png`；`Display_Item.asset` / `Path_Item.asset` 双写登记（`exportCode: 0`，纯配置表驱动）。卡 `130195` 的 `DK_Icon` 同步改用它。

旧方案为什么不行：原先沿用的 `DK_icon_global_HalfPriceCoupon` 印着「-50%」，与 4~6 折不符；现有券图标都带固定折扣数字（`icon_global_Voucher_gold*/silver*`），黑五邀请函图标属于同节日道具 `1244`。

### 2.2 PackAllowance `101`~`104`

| ID | Item | Price（折扣价） | Discount | Tag | 对应礼包 |
|---|---|---|---|---|---|
| 101 | 1277 | `111`（$19.99） | 400 | 1000% | 130196 团购礼包（原价 `116` $49.99） |
| 102 | 1277 | `107`（$9.99） | 500 | 800% | 130197 感恩之翼礼包（原价 `111` $19.99） |
| 103 | 1277 | `103`（$2.99） | 600 | 670% | 130198 黑五钥匙礼包（原价 `105` $4.99） |
| 104 | 1277 | `103`（$2.99） | 600 | 670% | 130199 黑五勋章礼包（原价 `105` $4.99） |

`Discount` 口径同行 `100`：`UIBtnPurchase.Refresh` 用 `Discount / 100f` 填进「可{1}折购买」，`400` 显示「4折」。

### 2.3 Pack `130195`~`130199`

公共列克隆 `130192`（海誓之约心意礼包，PackType=1 + 活动绑定），清掉入口图、拍脸、公会礼物等列。

| ID | 名称 | Price | Content | Allowance | Tag |
|---|---|---|---|---|---|
| 130195 | 黑五省省卡 | 105 | 67122 | 空（=卡） | 超值 |
| 130196 | 黑五团购礼包 | 116 | 67123 | 101 | 400% |
| 130197 | 感恩之翼礼包 | 111 | 67124 | 102 | 400% |
| 130198 | 黑五钥匙礼包 | 105 | 67125 | 103 | 400% |
| 130199 | 黑五勋章礼包 | 105 | 67126 | 104 | 400% |

五行都是 `PackType=1`、`BuyCount=1`、`TimeCycleID=6001`、`HeadShowTime` / `PopUp` 空。

⚠️ **`TimeCycleID` 必填**：`gdconfig/Tools/table_exporter/PostProcessData.py` 的 `deal_pack_data` 规定 `PackType==1` 且 `TriggerType!=1` 的礼包必须配 `TimeCycleID`，且该 TimeCycle 须 `TriggerType=5`、在 `PlayerUseCfgIds` 内，否则导表抛 `Pack ID: … 没有配置TimeCycleID`（2026-11-03 实证）。选 `6001`：不限时、不循环（26黑五节锚点礼包 `130109~130113` 同值）；**不要用 `130192` 的 `6002`**，那是周循环（备注「每周限购1次」）。**未实证**：周循环是否会按周重置本活动礼包的购买次数；一旦重置就会破坏「券数 = 礼包数」的等价约束，所以直接用不循环的 `6001` 规避。

### 2.4 ActvOnline：新增 `100691`，修改 `100652`

新增 `100691`（克隆 `100652` 黑五累充）：

| 字段 | 值 |
|---|---|
| `列1` | `26黑五节-黑五省省卡(UIOverride=UIActvSavingCard;卡发折扣券x4+4礼包折扣;阶段奖TaskType904)` |
| `ActvName` / `ActvDesc` | 黑五省省卡 / 购买省省卡，活动礼包全部折扣！ |
| `ContentID` / `ActvType` | `8504` / `5` |
| `TimeController` / `PlayerLv` | `0`（iGame 部署）/ `6,99` |
| `ActvRule` / `MailID` | `16089` / `101109` |
| `ActvIcon` / `ActvImg` | `DK_img_Activity_bf_icon_1` / `DK_img_Activity_bf_bg_14`（同黑五累充） |
| `CloseType` | `1`（同组 `100652` 先例。留空时按表头说明「奖励领取后即关闭」；**未实证**：这种关闭是否走 `RealRemoveActivity` 并连带回收绑定礼包） |
| `GroupId` / `Priority` / `ServerMergeShield` / `TopResource` | `168` / `994` / `1` / `1242` |
| `ItemRecycle` | `1277,2100` |
| `ActivityBoundPacks` | `130195\|130196\|130197\|130198\|130199` |
| `UIOverride` | `UIActvSavingCard` |

⚠️ **`ItemRecycle` 的补偿 RewardID 不能填 0**：`actvonline_def.py` 校验「itemId不能为0和rewardId不能为0」；运行时 `EndowHelper.CheckGIDAvaliable` 对不存在的 RewardID 还会打 Error。所以 P2 的「不补偿」做不到，改为象征性补偿 `2100`（1 钻石/张；同级先例：`101361` 等活动用 `2100` / `2102`）。

修改 `100652` 黑五累充的 `RechargePointPackWhitelist`：末尾追加这 5 个包，计入黑五累充（902 按实付档位积分）。⚠️ `dev_festival` 上这一格比 `dev` 短（没有 `130192~130194`、`4920xxx`），移植时只在 `dev_festival` 现值末尾追加这 5 个包，没有带入 `dev` 独有的那些 ID；两边合并时按 cell 级合并处理。

### 2.5 ActvTask `850401`~`850403`

| ID | ContentID | TaskType | Count | Parameter1 | PreTrace | Reward |
|---|---|---|---|---|---|---|
| 850401 | 8504 | 904 | 1 | 8504 | 1 | 67127 |
| 850402 | 8504 | 904 | 3 | 8504 | 1 | 67128 |
| 850403 | 8504 | 904 | 4 | 8504 | 1 | 67129 |

### 2.6 TaskType `904` ActvBoundPackBuyCount

`EventTxt` / `EventTxt2` =「购买活动礼包{0}次」，备注列写明计数口径。`tasktype_def.py` 的 `SPECIAL_PARAMS_COUNTS` 已加 `904: 2`；导表生成物 `client/Assets/Scripts/CSSharedHotfix/Common/Task/TaskType.cs` 中为 `OneParameterKey<int> ActvBoundPackBuyCount`（已核）。

### 2.7 Reward `67122`~`67129`（2026-11-03 已确认）

参照 26黑五节锚点礼包（`130109~130113`：每 $4.99 = 黑五钥匙 20 + 钻石 2500 + 100 VIP 点数 ×25）按原价定量：

| RewardID | 用途 | 内容 |
|---|---|---|
| 67122 | 省省卡 $4.99 | 黑五省省券 ×4、黑五钥匙 ×20、钻石 ×2500、100 VIP 点数 ×25 |
| 67123 | 团购礼包（原价 $49.99） | 黑五钥匙 ×200、黑五纪念勋章 ×150、钻石 ×25000、100 VIP 点数 ×250 |
| 67124 | 感恩之翼礼包（原价 $19.99） | 感恩之翼（7d）×1、黑五钥匙 ×80、钻石 ×10000、100 VIP 点数 ×100 |
| 67125 | 黑五钥匙礼包（原价 $4.99） | 黑五钥匙 ×30、钻石 ×1500、100 VIP 点数 ×25 |
| 67126 | 黑五勋章礼包（原价 $4.99） | 黑五纪念勋章 ×25、钻石 ×1500、100 VIP 点数 ×25 |
| 67127 | 阶段 1（买 1 个） | 黑五钥匙 ×10 |
| 67128 | 阶段 2（买 3 个） | 黑五钥匙 ×20、黑五纪念勋章 ×20 |
| 67129 | 阶段 3（买 4 个） | 黑五钥匙 ×30、黑五纪念勋章 ×50 |

A 列 ID `82190101~82190123`（表尾、组内连续），`DisplayOrder` 组内从 1 递增（[`config-tsv-constraints.md`](../../.agents/references/config-tsv-constraints.md) §Reward）。worktree 版用的 `82190006~82190028` 在 `dev_festival` 上已被「与她同游四期」等占用（`82190006~82190042`），移植时整组搬到 `82190101` 起，RewardID `67122~67129` 不变。注意：黑五钥匙 `1242` 在黑五福箱 `101047` 结束时被回收、黑五纪念勋章 `1243` 在黑五珍宝集市 `101357` 结束时被回收（两者的 `ItemRecycle` 列），本活动档期需落在这两个活动的窗口内。

### 2.8 RuleTips `16089` 与 Text

- RuleTips `16089`：活动说明，按真实折扣「4~6折」描述。
- Text：配置格子 14 个新 key 追加新行、13 个 key 并入既有同中文行复用译文；另加界面用 `Text_SavingCard_BuyOriginConfirm` / `Text_SavingCard_StageTitle` / `Text_SavingCard_StageProgress` / `Text_SavingCard_StageNeed`。16 语种齐全。`Text_SavingCard_BuyOriginConfirm` 的简中 / 繁中在实机上「？」单独掉到第二行，已缩成「尚未购买{0}，确定以原价购买吗？」（19 字，一行放下；其他语种未改）。`python scripts/i18n_check.py all --since <merge-base>` 0 ERROR，`gen_i18n` 编译通过（2026-11-03）。

## 3. 取号记录

2026-11-03 在本工作区、`origin/dev`、`origin/dev_festival` 三处同时核对均空闲后取号：Item `1277`、PackAllowance `101~104`、Pack `130195~130199`、ActvOnline `100691`、ActvTask `850401~850403` / ContentID `8504`、RewardID `67122~67129`、RuleTips `16089`、TaskType `904`；移植到 `dev_festival` 时 Reward A 列改为 `82190101~82190123`（见 2.7）。合并前若别的分支先占了其中任何一个，需改号（互相引用处见上文各表）。复核示例：`git fetch && git grep -nP "^904\t" origin/dev origin/dev_festival -- gdconfig/tsv/TaskType__TaskType.tsv`，应 0 命中。
