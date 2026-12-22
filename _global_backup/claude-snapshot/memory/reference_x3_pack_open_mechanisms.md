---
name: reference_x3_pack_open_mechanisms
description: "X3 礼包靠什么触发/显示——OpenActv 常为空时的 4 类开启机制速查；问\"礼包怎么开/为啥不显示\"先读"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 83315ed9-056a-42dd-a38f-ffd420801357
  modified: 2026-07-29T13:25:01.663Z
---

X3 一个 Pack 能不能在玩家端弹出来，**不只看 `Pack.IsOn` 和 `OpenActv`**——很多节日包 `OpenActv`/`ContentID` 都是空的，靠**外部表反向引用 + TimeCycle 窗口**才显示。问"这个礼包怎么开 / 为啥不显示"时，按 PackType 反查下面 4 张绑定表（用全仓 grep 礼包 ID，排除 `Route__RouteLevels`/`UnitConfigMonster` 的 ID 撞车命中）。

## 四类开启机制（按 PackType 判断）

| PackType | 类型 | 靠什么开 | 绑定表 |
|----------|------|---------|--------|
| **1**（UIType=3） | 英雄晋升礼包 | 玩家持有该英雄 + 进晋升界面触发；售卖窗口走 TimeCycle | `PackHeroPromotion__PackHeroPromotion`（行=某英雄某段晋升→PackID）+ 可能挂 `PackTypeInfo` 商城推荐位 |
| **15** | 道具获取弹窗礼包 | 玩家在"道具获取"入口点对应道具时弹出；常驻看 TimeCycleID | `ItemObtain__ItemObtain`（行=某道具获取入口→引用 PackID）+ `Pack.TimeCycleID` |
| **16** | 活动礼包（拜访礼包等） | 靠独立活动开启，**ActvType=56=拜访礼包** | `ActvVisitPack__ActvVisitPack`（行 `PackID` 列指向 Pack）→ 对应 `ActvOnline` type=56 活动需部署 |
| 11 / 15 | 链式/锚点 | 父链或活动面板引用 | `Pack__ChainPack.PackList` / `ActvOnline.ChainPackID` |

## 触发字段（Pack__Pack 自身）
- `TriggerType=1` → `TriggerParameter` 填 **TimeCycle ID**（不是单独的 TimeCycleID 列）；其余 TriggerType 见表内说明行（2=等级 5=买指定包 9=获得英雄 12=任务计数…）。

## ★TriggerType=1（timecycle推送）只看 TC 配置窗口，跟"活动在不在用这条TC"无关（2026-06-30 代码实证·深海头像框案）
**结论：把礼包挂在某活动用的 TC 上，部署/触发那个活动 ≠ 能把礼包带出来**。礼包 `TriggerType=1` 是否推送 = `IsTimeCycleOpen(TC, now)` 是否 true，而它**只读 TimeCycle 表配置的 StartTime/Duration**，不看有没有 ServerActivity 实例在用这条 TC：
- 链路：`GiftMeta.cs:2621`(取 TriggerParamVals[0]=TimeCycleID) → `TimePointCondition.cs:40/59`(`IsTimeCycleOpen`) → `TimeCycleMeta.cs:118-148` → `TimeCycleMgr.IsOpen`(`TimeCycleMgr.cs:92-110`：查 `mStartTimes/mEndTimes`，这俩**只由 TC 表配置算出**)。
- 活动创建 `ActivityMeta.cs:1642-1643` 只是**读** TC 窗口给活动实例当 start/end，**不反写** TC 开放状态。
- **深海头像框实证**：Pack 211019(TriggerType=1/TriggerParameter=1830·黑猫standalone·无ActvOnline) 挂 TC1830，而 TC1830 配置窗口=2020-01-01+14d(过期占位·备注"iGame部署带上")→ `IsTimeCycleOpen(1830)` 恒 false → **转盘101025(TimeController=1830)即便 iGame 部署上线，也带不出头像框**。"iGame部署带上"对 standalone 礼包是一厢情愿。
- **要让 standalone(TriggerType=1)礼包出现**：必须让它的 TC **配置窗口真覆盖目标时间**（生产=新建/改 TC 填节日正式档期；本地测试=指永久 TC 6001 或把该 TC 窗口改到当前服钟）。**这类包没法跟 iGame 动态档期联动**——节日靠 iGame 控时(TC=0)的活动，standalone 包蹭不到。
- **想"真跟活动一起上下线"只有一条路**：被活动引用（如 ChainPack 被 ActvType=63 活动挂，见本文 §四类机制 + 装饰106103/ChainPack700 案），代价=礼包变成那个活动 UI 里的一档，不再是独立弹窗。
- `TimeCycleID` 列（col19）= 礼包自身**售卖循环窗口**，与 TriggerType 的推送是两回事。
- ⚠️ **`Pack__Pack.tsv` 表头在 row5（英文字段名），数据 row6 起**——不是标准 7 行头！脚本定位列别套通用 row7。

## 实战陷阱（2026-06-08 情人节包 210716/210717/210718 查询）
- 三个同节日包开法各不同：210716=英雄晋升触发 / 210717=拜访礼包活动(ActvVisitPack 5603,type=56) / 210718=道具获取弹窗(ItemObtain 100329)+TimeCycle 6001(礼包-永久)常驻。
- **TimeCycle 名字是历史复用残留**：TC 1826 名"白色花嫁活动"(2026-02-06起10天,情人节)，却被"夏日柔情海湾"拜访礼包活动(ActvOnline 105603,type=56)复用绑定——看 StartTime 实际值判断窗口，别信名字（见 [[feedback_x3_timecycle_name_legacy]]）。
- 节日过期后这些包玩家端开不出来=TimeCycle 窗口已过；想重开要新建/改 TimeCycle 到目标日期，别直接改被其他活动复用的 TC。

## ★锚点礼包/PackType15「道具获取」靠 ItemObtain 表触发显示（2026-06-17 世界杯实证，查"锚点不显示"先看这）
PackType=15 的"抽奖券-道具获取"锚点礼包(纯券、4档$4.99-99.99)**自身 Pack 行的 TriggerType/Param 全空**，不靠 Pack 行触发——靠 **`ItemObtain__ItemObtain.tsv`(道具获取途径表)** 挂出来：
- 机制：`ItemObtain` 一行 = 某道具的一条"获取途径"。`ObtainType=7`(礼包快捷购买) + `Value=礼包id数组(竖线分隔,如 210612|210613|210614|210615)` + `ObtainName=道具名`。玩家在该道具的"获取途径/在哪买"面板看到这4档锚点礼包。
- **双向挂钩缺一不可**：① ItemObtain 表有这行(Value=锚点包ids) ② **道具(券) Item 行的 `ObtainID`(**col11**,1-indexed) 列出这个 ItemObtain 行 id**(尼罗券1128 ObtainID=`503|504|599|100313|100310|...`,100310 就是锚点包那行)。少②=道具不引用→锚点不显示。
- **换皮坑(世界杯实证)**：clone 锚点 Pack(PackType15)只复制 Pack 表，**漏了 ItemObtain 注册 + 券 ObtainID**→锚点永不显示。修=新建 ItemObtain 行(clone 尼罗100310,Value换WC锚点包ids,ObtainName换券名) + 把新行id写进券 Item.ObtainID。ObtainType 速查(ItemObtain row3注释):1宝箱/2快捷购买/3礼包/4商店/5界面/6兑换/7礼包快捷购买。
- **🔑活动界面顶部资源位的「+」按钮 = 同一个 Item.ObtainID 开关**（2026-07-28 马戏福箱实证，代码判据）：`UITopResource.ResEntry.cs:69/124` → `mBtnAdd.SetActive(resID==GOLD_BRICK || UIHelper.CanShowItemObtain(resID))`，而 `UIHelper.ItemObtain.cs:28` = `CItem.I(id) is { ObtainID: {Count:>0} }`。所以**货币栏没「+」= 该道具 Item.ObtainID(col11) 是空的**，不是客户端 bug、不用改 prefab，配置回填即修。
- **复发实例(2026-07-28 马戏门票1209)**：ItemObtain 行(id=1209,type5跳活动101026)**和**锚点包 13025-13028(PackType15,已 IsOn=1)**两头都早配好了，唯独 `Item.1209.ObtainID` 空**→顶部门票无「+」。修=新建 ItemObtain 100511(type7,Value=13025\|13026\|13027\|13028) + Item1209 ObtainID=`100511`(dev_festival `77291228`+`e3fbb80e`,jolt #2177/#2179 SUCCESS)。**惯例(用户2026-07-28拍板)：活动货币的 ObtainID 只挂 type7 快捷购买那一条，别把「跳本活动」的 type5 行也串上**——玩家在该活动界面点「+」看到跳回自己的入口=冗余；世界杯券1146 亦只挂快捷购买。**验收姿势=别只查"包配没配"，要正查 Item.ObtainID 这个末端开关**；同批遗留:Item1211 扭蛋币 ObtainID 仍空、ItemObtain 1211/1212 行缺 JumpType。

## ★链式礼包「售罄」清不掉的机制（2026-07-21 马戏扭蛋机实测）
- 链式礼包购买记录存**玩家身上** `GiftMeta` 的 `giftInfo.extraInfo.chainInfo.purchaseNums[tier]`（键=活动gift id，如活动101027），**跟活动实例无关**——`GMRemoveServerActivityByCfgId`+重开活动**清不掉**（"下再上活动"对售罄无效）。
- 每档 `PackDailyRefresh`（`ActvOnline` 字段，col随表变、按字段名 index）=false 时=**买断（每号每档一次）**，售罄即永久=正常设计非bug；=true 才每日刷新。
- 重置只有一条内部路径 `ResetDayChainGift(giftID)`（清 purchaseNums 字典），**仅在 `ActivityMeta.OnDayUpdate` 且 `cfg.ChainPackID>0 && cfg.PackDailyRefresh` 时触发**——DailyRefresh=off 则跨天也不清。**无任何 GM 直接清链式购买**：`GMResetGiftPurchaseNum(giftId)` 只清顶层 `giftInfo.purchaseNum`，碰不到 chainInfo。
- 测试要重置售罄：①换没买过的号（最净）②改 MongoDB `gs_game_<sid>` 玩家 gift 数据清 purchaseNums ③若策划本就要可重复买=改配置 PackDailyRefresh=1（是设计改动，别当修bug）。
- 判"售罄是不是bug"口径：先查该活动 PackDailyRefresh——off=买断正常，全售罄=测试号买满，不是配置错。
- ⚠️`Pack__Pack.tsv` 的限购列 = **col20 `BuyCount`「周期内限购次数」**（表头字段名在 **row5**，非标准7行头，用 csv 解析按字段名 index）。
- 🔴🔴**链式礼包每档 BuyCount 必须≥1，配 0 = 永久售罄 BUG（2026-07-22 马戏扭蛋机实证修复，别再误判）**：逐档购买校验 `GiftMeta.cs:1480-1485` = `if (purchaseNum >= cfg.BuyCount) return ErrCodeGiftBuyLimit`。BuyCount=0 时 `0>=0` 恒真 → 从第一次点就"已达上限"→**全档永久售罄，干净号也一样**。马戏 704 的 5 档(13029-13033)全配 0 → 全售罄；工程里其他所有链式礼包(326/401/402...)每档都是 **1**（买断一次）。修=BuyCount 0→1。**⚠️先前误判纠错**：曾据"链式售罄清不掉+PackDailyRefresh=off"断言"非bug=测试号买满"——错，真因是 BuyCount=0；"售罄清不掉"（chainInfo 存玩家/无GM清）那套机制描述对，但那是"买断后"的表现，不解释"从没买成就售罄"。判链式售罄先查各档 **BuyCount 是不是 0**（=bug），再谈买断/测试号。
- 可重复买(每天刷新)才看活动 PackDailyRefresh；买断一次靠 BuyCount=1。

## ★链式礼包 3 种显示模式 by CustomParameters[0]（2026-07-22 马戏扭蛋机实证）
`ChainPack.CustomParameters[0]` 决定链式礼包界面形态（`GiftConst.CHAIN_PACK_MODE_*`）：0=默认逐档链式 / 1=海妖 / 2=海妖破冰 / 3=MULTI_TIER(多档位,UIRecharge商城) / 4=TIERED(阶梯,买后解锁下一档) / **5=COMBINATION(3列宝箱并排,各档独立买+可选全购,走 UICombinationPack)**。
- **要"多档同时并排显示"= mode 5**（参考线上 ChainPack 675/676「超值1+1」）。CustomParameters 格式 `5|全购包id|heroCfg|heroSkin`——**全购包id 留空/不填则自动隐藏"一键全购"按钮**（`UICombinationPack.RefreshBuyAllButton: buyAllPackID<=0→SetActive(false)`），只要三档并排不要全购就填 `5` 一个值。PackList 最多 3 列。
- 🔴**路由 BUG 已修（2026-07-22）：`UIHelper.OpenChainPack(activityID)`（活动入口用）原把 COMBINATION 也丢给 UIRecharge 礼包墙**（`UIHelper.Activity.cs:571`），点入口跳礼包墙而非三列窗；而 `OpenChainPackByGiftID` 才正确路由 COMBINATION→UICombinationPack。已修 OpenChainPack 拆出 COMBINATION→UICombinationPack。**任何走活动 GiftEntry(SetActivityBaseInfo goGiftEntry→OnBtnGiftEntry→OpenChainPack)+mode5 的活动都曾中招**，非马戏专属。
- 🔑**链式礼包 5 种界面类映射（2026-07-22 全摸清，UIRecharge.ShowSubShop switch + OpenChainPack）**：mode2海妖破冰→UIMechaStaircasePack / mode3多档→**UIMultiTierPack(竖排TierItem列表+FinalTier)** / mode5组合→**UICombinationPack(3列宝箱并排,可WndMgr.Show独立弹)** / mode4阶梯→UITieredPack(买后解锁下一档) / 默认0→分两条：`OpenChainPack`标准路由→**UIChainPack(免费档常显+付费档逐档,"买一档显示一档"根源)** ，而`UIRecharge.ShowSubShop`默认→**UIChainPackFullScreen(foreach全PackList全档竖排滚动,只在商城子页用无独立先例)**。
- ⚠️**"多付费档一次全显示"的坑**：UIChainPack(标准mode0)对**纯付费档链**是逐档显示;要全档竖排=UIChainPackFullScreen(但它是IRechargeContextUI商城子页,独立弹`WndMgr.Show<UIChainPackFullScreen>`未验证);要3列并排=UICombinationPack(mode5,已验证可独立弹)。开箱(678)看着"满列"是因为它有免费档交替,不是付费档全显。

## ★自选宝箱怎么配：`UseEffect=20` + `UseParameter` 指向 **Reward 组**（2026-07-29 摸清）
- 配方（照 `Item 1154` 四强表情自选宝箱 / `1080` 头像框自选礼包）：
  `Item`：`Type=20`(自选宝箱) / `UseType=2` / `UseEffect=20` / **`UseParameter = Reward组ID`**
  → 该 **Reward 组的每一行 = 一个可选项**，玩家开箱后从中选 1（1154 的组 291204 有 8 行＝8 个表情）。
- 🪤**别被 `Pack__OptionalPack` 带偏**：那张表是**礼包内自选**的另一套机制（`Content` 格式 `ItemID,Num|ItemID,Num`，一行是一个礼包的组合内容），跟"开箱二选一"不是一回事。判别法＝看 Item 的 `UseEffect`：20 走 Reward 组。
- 落地实例：马戏节「返场船只皮肤自选宝箱」`Item 1216` → Reward 组 `30996`（15155 天马启航号永久 / 15135 炽焰龙舟永久），兑换商店 15000 勋章，commit `95d3166c`。
- 💡**船只皮肤道具的号段规律**：`150X1~150X5` 一款五档＝`1=3d / 2=7d / 3=15d / 4=30d / **5=永久**`（个别款有 1d 变体占号）。返场/宝箱要给的是**永久档**（×××5）。全部永久档＝15015/15025/15035/15045/15055/15065/15075/15085/15091/15111/15125/15135/15145/15155（15160 天马航迹是航迹特效非船皮）。

## ★ItemObtain 的 i18n：获取途径名与道具名**共用一行复合 key**（2026-07-28 马戏扭蛋币实证）
- Text 表里是 `TXT_Item_Name_1209|TXT_ItemObtain_ObtainName_100511` 这种管道复合 key 挂**同一行译文**（因为获取途径面板显示的就是道具名）。
- **所以新建 ItemObtain 行不必新翻 16 语**：把 `TXT_ItemObtain_ObtainName_{新ID}` 追加到该道具已有的 `TXT_Item_Name_{itemID}` 行的 key 列即可，直接复用现成翻译。（100512 扭蛋币照此挂到 `TXT_Item_Name_1211`）
- ⚠️反过来也是坑：新建 ItemObtain 却没挂任何 key = 获取途径面板条目名空白（与 ChainPack 标题空白同源，见下条）。

## ★链式礼包弹窗「标题空白」= 缺 i18n key，不是 prefab 问题（2026-07-28 马戏扭蛋机实证）
- `UICombinationPack.cs:116` `mTextTitle.text = chainCfg.Name`，而 `CChainPackCfg.Name` 走 `CfgProtoTextEx.cs:1413` 的 `TXT_ChainPack_Name_{ID}`；`CfgHelper.cs:117` **查不到 key 就返回 `string.Empty`**——所以缺 key 的表现是**标题空白**，不是显示 key 名，极易误判成 prefab 没绑文本节点。
- **自查工具（配置仓自带，别手翻）**：`python scripts/i18n_check.py refs --json` 会直接点名 `{"missing_key":"TXT_ChainPack_Name_707","cell":"高级扭蛋券礼包"}`。**新建 ChainPack 行后跑一次**即可根治。
- 实证：707「高级扭蛋券礼包」/ 708「寻宝门票特惠」都缺（同批建的行一起漏），对照组 675/676 有 key 则标题正常。

## ★链式礼包买空后「点了没反应」= 开窗即自关，跳转入口全部变死按钮（2026-07-28 运行时堆栈实证）
- `UICombinationPack.RefreshView`（`UICombinationPack.cs:109-114`）：`CheckChainPackFullyExhaustedForShop(activityID)` 为真 → `CloseSelf()`。全档 `BuyCount=1` 且都买过 → 窗口开出来 **8ms 内自关**，肉眼就是"点了没反应"。Editor.log 里能看到 `Show<UICombinationPack>` 紧跟 `hide ui UICombinationPack cost:00:00:00.008`。
- **牵连两类入口，都要各自加兜底**：①活动界面的礼包入口按钮（显隐口径 `UIHelper.ShowActivityGiftEntry→CheckBuyAllChainGift` **只在 OnShown 调一次**，开着界面买空则按钮维持旧态）→ 订阅 `TEventType.BuyGiftSuccess` 当场重刷；②"资源不足跳礼包"这类代码跳转（如扭蛋机付费机缺券）→ 跳之前先判买空，买空则退回普通错误提示。
- 🔑**判据必须用 `CheckChainPackFullyExhaustedForShop`，不能用 `CheckBuyAllChainGift`**：后者含付费进度耦合、且不排除不限购档（`GiftMeta.API.cs:109` 注释写明两者语义不同）→ 用错会漏判，仍然跳过去仍然自关。

## ★成就礼包（AchievePack）机制全链 + 「成就礼包没了」排查口径（2026-07-28 代码+bytes 实证）
表 = `Pack__AchievePack.tsv`（一行 = 一个"礼包组"，PackList 挂 11 档 Pack）。大富翁/航海之路系的成就礼包全在这。
- **两个 ID 字段各管一件事，别混**：
  - `TriggerParameter`(col9) = **ActvOnline 活动 ID**（如 102804）→ 管**服务端建组实例** + **客户端按钮显隐**。
  - `Target`(col5) = **ContentID**（如 2804；机甲版语义则是机甲 cfgID）→ 管**面板开出来找哪个 gift**（`GetFirstAchievementPackGiftByTarget`）。
  - 两者填错任一个，症状不同：TriggerParameter 错=**按钮压根不显示**；Target 错=按钮在、点开列表空。
- **按钮显隐 = 纯配置判定，不看有没有 gift 实例**：`UIActvVoyage.cs:112` → `HasAchievementPackGroup()`（:907）拿 `TriggerType=14` 的所有组，比 `TriggerParamVals[0] == 当前活动 cfgID`。所以**按钮不见 = 玩家开的那个活动 cfgID 跟表里对不上**（常见=开的还是老活动实例，如航海 102801 老壳 vs 新 102804），不是导表/客户端问题。
- **组实例创建有 3 条路**（`GiftMeta.AchievePack.cs`）：①`InitAchievePacks`（登录时，**只对配了 TimeCycle 且当前 open 的组**建）②`OnTimeCycleStartAchievePack`（TC 开始）③`ActivityVoyageCondition.OnAddActivity`（:143-171，活动加进玩家 dict 时按 TriggerParameter 匹配建）。GM 开活动也走 ③（`ActivityMeta.cs:2317`），所以 GM 开的活动照样有。`HasAchievePackGroup` 按 groupCfgID 去重。
- **档位解锁**：`TriggerType=14`+`UnlockTypeList=3`(圈数) → `CheckAchievementPackUnlockByVoyageLap`，走圈时按 `UnlockParameterList` 门槛逐档解锁。
- **排查顺序（"成就礼包没了"）**：① 先问是**按钮不见**还是**点开空** ② 按钮不见→查玩家身上跑的活动 cfgID 对不对得上 TriggerParameter ③ 点开空→查 Target 和服务端 gift 实例 ④ 最后才怀疑配置/导表（bytes 可用 protobuf 手解验证，见下）。
- **验 bytes 姿势**：`client/Assets/Res/Config/ProtoGen/AchievePack.bytes` 用裸 protobuf 解析即可核（字段号 1=ID 4=Icon 5=PackList 6=Target 7=UnlockTypeList 8=UnlockParameterList 9=TriggerType 10=TimeCycle 11=TriggerParamVals；packed varint）。Name 是 LC 文本 id 不落字符串，别拿 grep 字符串判"行在不在"。
- 🔴**实战 BUG（2026-07-28 发现并修复✅）**：AchievePack 行 **106**（马戏巡游 Target=2803）`TriggerParameter` 写成 **102802**（深海活动 ID），应为 **102803**。源头 commit `016770b7`（马戏换皮批次9）出生即错（从行104 克隆没改），非合并合坏。后果=**马戏巡游里成就礼包按钮不显示**、11 档（2801012–2801022）全卖不出去；且深海 102802 会被挂上 104+106 两组，106 成孤儿。修复=dev_festival `7bfde274`（本地 ExportTable exit0 + Jenkins 导表 #2204 SUCCESS）；⚠️ **dev 分支上行106 仍是 102802**，等 dev_festival→dev 发版合并带过去。**教训：换皮克隆 AchievePack 行必须同时改 Target(ContentID) 和 TriggerParameter(活动ID) 两个 ID**，只改一个就是"按钮不显示"或"点开空"。

## 关联
- [[reference_x3_config_library]] §2.2 礼包族 · [[reference_x3_timecycle]] · [[reference_x3_pack_panel_rendering]] · [[reference_x3_pack_tab_icon]]

## ★ObtainType 7 vs 10：想配「锚点快捷购买」得先有 PackType=30 的独立锚点包（2026-09-01 弹珠实证）
上文 ObtainType 速查（1宝箱/2快捷购买/3礼包/4商店/5界面/6兑换/7礼包快捷购买）**不全**，实际还在用 8/9/10。
配道具获取途径前先分清这两条路，**选错会指向一批不存在的包**：

| ObtainType | 叫法 | 指向的 Pack 类型 | 先例 |
|---|---|---|---|
| **7** | 赠礼包 / 礼包快捷购买 | **PackType=11 链式礼包档位**（ChainPack 的付费档） | 1211 节日扭蛋币 → `ItemObtain 100522` → 13031/13032/13033 |
| **10** | 锚点快捷购买 | **PackType=30 独立锚点包**（专为该道具建的直购档） | 1209 马戏门票 → `100511` → 13025/13040/13026-28；1212 高级扭蛋券 → `100508` → 13034-13038 |

⇒ **判据 = 该道具有没有 PackType=30 的专属锚点包**。没有就只能走 type7 指链式档位（弹珠即此例：
实查含弹珠道具的 PackType 15/30 包 = **0 个**，能买到 1214 的只有 `ChainPack 855` 的付费五档
231602/604/606/608/610，故 `ItemObtain 100563` 用 type7）。想要 type10 的独立锚点＝**新建 5 个真金 SKU**
（Pack + Reward + i18n + IAP 主数据同步 + 累充白名单回补），是另一摊活，别默认顺手做。

**只给"买得到"的道具配**：同批 1215 弹珠币 / 1217 超级弹珠 / 1218 高级兑换券 实查无任何真金礼包在卖
（只能玩法内产出）⇒ 不挂快捷购买。判法＝反查 `Reward` 里发该道具的组 → `Pack.Content` 指向这些组且 `Price` 非空的包。

### ☠ 三个落地坑（都在本次踩到/绕过）
1. **`ItemObtain__ItemObtain.tsv` 是 16384 列病态宽表**（同 ActvBattlePassScore）。新增行**必须克隆源行、保持精确字段数**，
   别自己 pad 到猜测宽度（gate 比对会 trim 尾部空列，但自己拼宽度容易错位）。
2. **ObtainName 的 i18n 要不要建 key，按同 ObtainType 的覆盖率判**：实测 type3/4/6=100%、**type7=99%(151/153)**、
   type5=88%、type2=6%、type1/9=0%。⇒ type7 必须建 key（漏了运行时名字为空）。
   写法＝**把 `TXT_ItemObtain_ObtainName_<id>` 打包进该道具既有的 `TXT_Item_Name_<itemid>` 行**（值就是道具名），零新翻译；
   范式 `TXT_Item_Name_1209|TXT_ItemObtain_ObtainName_100511`。
3. 🔴 **打包 key 之前必须先查 base key 是不是重复出现在多行**（2026-09-01 踩到并撤回）：
   `TXT_Item_Name_1211` 在 Text 表里**同时存在于两行**，脚本按 key 匹配会给两行都追加 ⇒ 制造重复 key（取首条，行为不可控）。
   ⇒ 追加前先 `grep -c`，命中 >1 就别自动改，先处理重复行。
4. ID 取号仍须 **dev + dev_festival + qa 三分支同查**：本次 `100562` 已被 `origin/dev` 占用，实际用 100563。

## 🔴 PackType=30 的 `ContentID` 必须填 **ActvOnline.ID**，填 ActvOnline.ContentID = 礼包永不显示（2026-09-16 挖孔实证）

**症状**：锚点礼包配齐了（IsOn=1 / Price / Content / Icon 全有），但活动窗内和点道具「获取途径」两处**都看不到**。

**根因**：`Pack.ContentID` 这一列对 PackType=30 而言存的是**活动配置 ID = `ActvOnline.ID`（6位，如 108501）**，
不是 `ActvOnline.ContentID`（4位，如 8501）。列名叫 ContentID 极易误填成后者——挖孔 `Pack.13701` 就填了 8501。

**代码判据**（`client/Assets/Scripts/UI/Actv/UIHeroExchangePack.cs`）：
```csharp
public static bool IsSameActivityFamily(int packContentID, int activityCfgID) {
    if (packContentID == activityCfgID) return true;                   // 8501 == 108501 → false
    return CActvOnline.I(packContentID) is { } packActv && ...         // CActvOnline.I(8501) → null → false
}
```
`CActvOnline.I(x)` 按**主键 ID** 查表，ActvOnline 里没有 ID=8501 这一行 ⇒ 两个分支全 false。
第二个分支的存在意义是「同族变体」：同 ActvType + 同 ActvOnline.ContentID 的多个活动变体（海妖转盘 106002 新服 / 106005 老服循环）
只需配一个代表 ID 即可覆盖全部 —— **但前提是你填的那个数本身是一个真实存在的 ActvOnline.ID**。

**两条展示路径同时断在这里**：
| 入口 | 断点 |
|---|---|
| 活动窗内礼包列表 | `UIHeroExchangePack.CollectActvWindowPackIDs(活动ID)` 遍历 Pack 表，`IsSameActivityFamily` false ⇒ 该档不进列表 |
| 道具「获取途径」(ItemObtain ObtainType=**10**) | `UIHelper.ItemObtain.TryGetOpenedActivityIDForActvWindowPack(packCfg.ContentID)` → `CActvOnline.I(8501)` 为 null，**连 ActvType 兜底分支都进不去**，直接 return false ⇒ 窗根本弹不出来 |

**自查姿势**：`Pack__Pack.tsv` 里筛 `PackType==30`，ContentID 逐个拿去 ActvOnline 的 **ID 列**核；
位数就是最快的指纹——X3 活动 ID 是 6 位（10xxxx），**出现 4 位数就是填错了**。挖孔那次全表 130 条 type30 里只有它一条是 4 位。
（同活动的 `Pack.2108501` 当初填对了 108501，所以窗里只显示它一档 —— 「窗里有别的档、就缺我这档」也是这个坑的典型表现。）

### 锚点礼包该怎么配：抄福箱（2026-09-16 实查范式）
| 活动 | 档数 | ContentID | TimeCycleID | BuyCount | Priority | 挂法 |
|---|---|---|---|---|---|---|
| 马戏福箱 101026「马戏门票」13025/13040/13026/13027/13028 | **5** | 101026 | 6001 | **0**(不限购) | 849→845 | `Item.1209.ObtainID` → ItemObtain 100511(type7) → Value 填**全部5个包** |
| 周年福箱 101031「周年庆典钥匙礼包」130063… | 5 | 101031 | 6001 | 0 | 849→ | 同上 |
| ❌ 挖孔 13701「能量铲补给」 | **只1档** | **8501**(错) | 6001 | **1** | 850 | ItemObtain 100572(type10) Value 只有 13701 |

⇒ 锚点礼包的标准形态 = **5 档（$4.99/9.99/19.99/49.99/99.99）+ ContentID=活动ID + TimeCycleID=6001 + BuyCount=0 + Priority 849 段 + ItemObtain 的 Value 列全部档位**。
只配一档 = 玩家只有一个价位可选，且 BuyCount=1 买完就没了（福箱惯例是不限购，锚点包本来就是"随时补货"的角色）。

### 「连锁礼包不显示」排查顺序（2026-09-16 挖孔实查，配置层三处都要先排除）
1. **ChainPack 行**：`TimeCycle` / `CustomParameters` / `Icon` / `MainBtn` **留空是常态**（228 行里 56 行 TimeCycle 空，大富翁 463、弹弹乐 855 全空照跑）。CustomParameters[0]=mode 决定开哪个窗，**空→mode=0→走老版 `UIChainPack`**，不是错。
2. **档位 Pack**：PackType=11，`ContentID`/`TimeCycleID`/`TriggerType` **也都留空**（463/855/859 一致）。别照 PackType=30 的要求去填。
3. **服务端建 gift**：`ActivityMeta.OnPostInit` 里遍历 `Data.activityDict`，`cfg.ChainPackID>0 && !HasGift(activityId)` 就补建，**每次登录都跑**（该段注释标着"临时兼容逻辑"）。⇒ 只要活动实例在、ChainPackID 配了，gift 不会缺。
4. **客户端入口**：`UIHelper.OpenChainPack(activityID)` 只看 `ActvOnline.ChainPackID`；按钮节点在 prefab 里查 `m_IsActive`。
⇒ 上面四条都过还是不显示，**基本就是测试服配置没更新到位**（导表没跑 / 热更没带上 / 活动实例是旧配置时建的），
   转去查 [[reference_x3_client_stale_config_diagnosis]] 与 [[reference_x3_kadmin_deploy]]（热更日志看 `ReloadTable finished N tables`）。

同族坑：AchievePack 要同时改 `Target`(=ContentID) 和 `TriggerParameter`(=活动ID) 两个 ID（见上文行106 实战 BUG）——
**Pack 这边则相反：ContentID 这一列要的就是活动 ID**。两张表列名相近语义相反，克隆换皮时最容易串。

## ☠ 导表硬闸门：PackType=1 的 TriggerType × TimeCycleID 组合（2026-09-01 连撞两次，别再试 TC=0）
校验在 `Tools/table_exporter/PostProcessData.py::deal_pack_data`（约 577 行）+ `def/pack_def.py:124`：

```python
if item.PackType == 1 and item.IsOn:
    if TriggerType != 1:
        TimeCycleID 必须 > 0
        且 TimeCycle[TimeCycleID].TriggerType == 5   # 触发后开始计时（相对）
        且 TimeCycleID ∈ TimeCycle.PlayerUseCfgIds
```
⇒ **合法组合只有两种**：
| TriggerType | TriggerParameter | TimeCycleID | 结果 |
|---|---|---|---|
| 空（不自动推） | 空 | **必须填**一个 TriggerType=5 的相对 TC（如 6014 售卖7天 / 6004 售卖2天） | ✅ 通过 |
| **1**（timecycle 推送） | **必填**一个 TC id | 可以是 0 | ✅ 通过，但行为=到点自动推 |

**两个实撞的报错**：
- `TimeCycleID` 清空 + TriggerType 空 → `Exception: Pack ID: 19242 没有配置TimeCycleID`
- 想用 `TriggerType=1 + 参数留空` 绕过上一条 → `pack_def.py:124 ValueError: invalid literal for int() with base 10: ''`（TriggerType=1 **必须**有参数）

⇒ **"PackType=1 且要 TC=0 且不自动推" 在导表层面不可能**。要"不自动推"就必须留一个相对 TC 占位（它只是形式字段：礼包实例由活动/GM 创建并显式传 start/end 时，购买校验走 `giftInfo.startTime/endTime`，不读 TimeCycleID）。

## ★ `Pack.HeadShowTime` 决定弹窗形态（2026-09-01 周年皮肤礼包实机实测）
`UIHelper.ShowPackCommon(giftID)` 按这个字段分流（`UIHelper.Pay.cs` ~1301）：
| HeadShowTime | 走哪条 | 表现 |
|---|---|---|
| **> 0** | `GetPagePackCommonData(giftID)` → 聚合窗 | 单包 + 底部**礼包页签轮播条**（同期在推的包并排） |
| **0 / 空** | `new UIPackCommonData{CurGiftID=...}` → `UIPackCommonPop` | **独立单包大弹窗**，不与别的包挤 |

☠ **活动绑定型礼包（gift 窗口来自活动实例）必须把 HeadShowTime 清 0**：聚合分支是按 HeadShowTime 那条**相对触发** TC 的窗口筛的，与活动窗口是两套口径 ⇒ `GiftInfos.Count = 0` ⇒ **弹窗静默不出，且会路由到 UIRecharge 且 Hidden**，看起来像"礼包没生成"。实机判据（一条 eval 就能定性）：
`UI.UIHelper.GetPagePackCommonData(<giftID>).GiftInfos.Count` —— 返 0 且 gift 实例存在 = 中了这个坑。
（`CConstCfg.MainPackSpecial` 收录的包也走独立弹窗分支，是另一条豁免路径。）

## ☠☠ `previewEndTime` 才是礼包「有没有常驻入口」的总闸（2026-09-02 周年皮肤礼包实证）

主城左侧礼包图标的产出在 `UIMainLeftPart.HandleGiftData()`，**顺序是先过闸再分流**：
```csharp
if (giftInfo.previewEndTime - now <= 0) continue;                  // ①总闸:不过就彻底没入口
if (!CConstCfg.Instance.MainPackSpecial.Contains(cfgID)
    && cfg?.HeadShowTime > 0) pageGiftDatas.Add(data);             // ②聚合成一个「礼包页签」图标
else                          giftDatas.Add(data);                 // ②独立一个礼包图标
```
⇒ **`HeadShowTime` 决定入口"长什么样"（聚合页签 vs 独立图标），`previewEndTime` 决定入口"存不存在"。**

`GiftMeta.GetGiftPreviewEndTime(cfgID, startTime, endTime)`（`GiftMeta.cs:343`）:
- `PackType == PACK_TYPE_SOLDIER` → `endTime`
- **`HeadShowTime <= 0` → 直接 `return -1`** ← 清了 HeadShowTime 就等于放弃常驻入口
- 否则按 HeadShowTime 那条 TC 算窗口

### 踩坑实录（含一次误诊）
`CreateGift` 有两个重载，**5 参重载的第 5 个位置参数是 `previewEndTime`**：
```csharp
CreateGift(long id, int cfgID, long startTime, long endTime, long previewEndTime, string reason, GiftExtraInfo extraInfo=null, long activityId=0)
```
写新交付链路时我硬传了 `0` ⇒ `previewEndTime=0` ⇒ 撞①总闸 ⇒ 礼包**只有弹窗、零常驻入口，关掉就再也找不到**。
☠ 更坑的是当时测到 `GetPagePackCommonData(cfgID).GiftInfos.Count == 0`，我**误诊成 HeadShowTime 的聚合口径与活动窗口冲突**，
把 HeadShowTime 清了——弹窗确实通了（绕道走「独立单包弹窗」，那条路不经过 HUD 列表），但**常驻入口被一起弄没了**，
而且 `GetGiftPreviewEndTime` 从此恒返 -1，等于把总闸焊死。**症状消失 ≠ 根因解决**的典型。

✅ **正解**：别自己传 0，一律 `CreateGift(id, cfgID, st, et, GetGiftPreviewEndTime(cfgID, st, et), reason, null, activityId)`
（`GiftMeta.API.cs:416/447` 官方两条路径都是这么调的），**并保证 Pack.HeadShowTime 配了 TC**（通常 = 自己的 TimeCycleID）。
**自检判据**：新礼包上线后，关掉弹窗回主城，左侧要么有独立图标要么在礼包页签里能翻到；**都没有 = previewEndTime 挂了**。

## 🔴🔴 「货币位没加号」判据修正：ObtainID 非空只是**必要非充分**（2026-09-09 弹珠 1214 实证）

上文「货币栏没「+」= Item.ObtainID 是空的」**不完整**，按它查会得出「配置没问题」的错误结论。两处修正：

**① 列号**：`ObtainID` 是 `Item__Item.tsv` 的 **col11**（1-indexed；表头 row3 该列标着外键 `ItemObtain`），
不是 col10（col10 全表几乎都是 `1`，是另一个字段）。验证法＝拿已知能显示的 `Item 1209` 马戏门票核，
它的 col11=`100511` 正好是 memory 里记的那个 ItemObtain 行号。

**② 真实判据链**（`UIHelper.ItemObtain.cs`）：
```
CanShowItemObtain(itemID)                       // :25
  → CItem.I(id) is { ObtainID: {Count:>0} }     // 非空，只是第一道
  → CanShowItemObtainAny(itemID, cfg.ObtainID)  // :341 逐条 ItemObtain 行判可用性
      → CanShowItemObtain(itemID, obtainCfgID)  // :359 前置 FunctionIsUnlock(cfg.FunctionUnlockID)
          → switch (cfg.ObtainType)             // ★ 每种 type 各自的可用性检查
```
⇒ **ObtainID 填了、ItemObtain 行也在、IsOn=1，加号照样可以不出现**——因为卡在 ObtainType 的分支检查里。

**③ ObtainType 7 vs 10 的分叉（本次根因，配活动货币锚点必看）**：

| type | 常量 | switch 分支行为 | 后果 |
|---|---|---|---|
| **7** | `FAST_BUY_GIFT_PACK` | `EnumerateBuyableGiftPackCfgIDs(itemID,cfg).Any()`，逐个包过 `CheckCanShowGift`+`CheckCanBuyGift` | Value 指向**链式礼包子档(PackType=11)** 时必然枚举为空 → **加号不显示** |
| **10** | `ACTV_WINDOW_PACK` | switch 里**没有 case**，直接落到函数末尾 `return true` | **无条件显示**加号 |

- 弹珠 1214 就是踩这个：`ItemObtain 100563` 填了 type=7、Value 指向 `ChainPack855` 的五个档位包
  （PackType=11、无独立 ContentID/TimeCycleID）⇒ 不是可独立购买的 Gift ⇒ 枚举空 ⇒ 没加号。
  马戏门票 1209 能显示，是因为它用 type=**10**。
- 🔑**type=10 原生支持链式礼包**（`UIHelper.ItemObtain.cs:143` 注释原话：「ChainPack 导表强制 PackType=11，
  不能为了列表样式改成 30。通过所属活动的 ChainPackID / ActivityBoundPacks 反查实例，仅改变获取途径展示，
  保留原购买链路」）→ 走 `TryGetOpenedActivityIDForChainPacks`：要求 Value 全是 PackType=11 且能从
  `ActvOnline.ChainPackID→ChainPack.PackList` 反查到**当前已开启**的活动，命中则弹 `UIHeroExchangePack` 竖排。
  ⇒ **想让链式包当获取途径，只改 ObtainType=7→10 即可，不必新建独立锚点包。**

**④ 两条路线怎么选**（2026-09-09 用户拍板走独立包）：
- *改 type=10 复用链式包*：一个数字，零新增配置；但玩家点「+」看到的是**逐档解锁的连锁包**，且依赖活动开启。
- *新建独立锚点包（PackType=30）*：**用户选这条**。范式＝扭蛋 `13034-13038`——它在链式包 `13029-13033` 之外
  另配了一组独立锚点，`PackType=30 / ContentID=活动ID / TimeCycleID=6001 / BuyCount=0 / PlayerLv=6`，
  美术走通用 `DK_img_gift_bg_28`+`DK_img_gift_bg_8`。**同时 ObtainType 仍要改成 10**（type=7 对
  PackType=30 也要过 CheckCanBuyGift，不如 10 稳）。给量直接抄同活动链式档，ROI 不走样。
- 弹珠落地＝Pack/Reward 各 `13045-13049`，见 `project_x3_anniversary_blockA` 台账。

**⑤ i18n 省事姿势**：新包名若与某个已有道具同名（如五档都叫「庆典弹珠」），
**把 `TXT_Pack_Name_<id>` 并进该道具 `TXT_Item_Name_<id>` 所在的合并 key 行**（col0 用 `|` 追加），
直接复用现成 18 语，零新增行零翻译。⚠️ 同名多档是惯例（马戏 13025-13028 四档全叫「马戏门票」，靠价格区分）。

## ☠☠ 改链式礼包某一档前，**必查这条 ChainPack 被几个活动共用**（2026-09-10 用户点醒）

改 `Pack__Pack.tsv` 某个档（BuyCount / 内容 / 价格）时，**影响面不是"这一个活动"**——
ChainPack 是跨活动复用的，一条链常被多个活动引用，改一档 = 所有引用方同时变。

**实测共用规模（dev_festival）**：
| ChainPack | 名称 | 被几个活动引用 | 引用方 |
|---|---|---|---|
| **463** | 活动豪礼 | **10 个** | 航海之路 102801/102804(常驻) / 马戏巡游 102803 / 尼罗航海 102808·102810 / 周年大富翁四期 102805·102806·102807·102809 |
| **711** | 周年福箱连锁 | **2 个** | 周年福箱池1(凌霜 W1-W2) 101031 / 池2(柳柳 W3-W4) 101032 |
| **855** | 弹弹乐豪礼 | 1 个 | 庆典弹弹乐 101030 |

⇒ 改 `207130`(链463 的档) 会**同时影响 10 个大富翁类活动，含往期尼罗/马戏和常驻版**；
改 `211120`(链711 的档) 会**同时影响凌霜池和柳柳池两期福箱**。
（后者是同一条链的两期，"一改两期一致"符合设计；前者跨了多个节日，改动前必须确认是否真要全改。）

### 查法（改前必跑，3 步）
```python
# ① 这个包被哪些 ChainPack 引用（>1 条 = 被多链共用，更危险）
for r in ChainPack: if pack_id in r.PackList.split('|'): hit
# ② 这些 ChainPack 被哪些 ActvOnline 引用
for r in ActvOnline: if r.ChainPackID == chain_id: hit
# ③ 顺带看该链的完整 PackList —— 同链里常混着往期节日的档（见下）
```

### 🪤 同一条链里混着**多个节日**的档，别按备注名想当然
福箱链 711 的 13 档里，`211109`~`211119` 备注全是「**26马戏节**活动-礼包免费/付费N」，
只有 `211120`/`211121` 是「26周年庆活动-…（新增档）」——**周年福箱直接复用了马戏的链，备注没改**。
⇒ 光看备注会以为"这是马戏的东西不该动"，实际它正在周年庆服役。
判断归属看**引用它的 ActvOnline**，不看 Pack 备注（同源坑见 [[feedback_x3_timecycle_name_legacy]]）。

### 💡 配置改动要不要客户端资源包 —— 见 [[reference_x3_client_resources]]「jolt 导表 ≠ 玩家生效」
⚠️ 2026-09-10 我在此处先写过「改 tsv 不需要 DLC」，**那是错的**（被用户当场质疑「客户端上面不是有打表的数据嘛」）。
**最终结论（2026-09-10 客户端程序口径）：只改配置不需要资源包/DLC，`改 tsv → 跑导表 → 同步配置` 即可，i18n 也一样。**我在这条上先答对、又过度纠正成错的、再改回来，来回反了两次，教训见 [[reference_x3_client_resources]] 那段。

## 🔑 改 `Pack.BuyCount`（限购）能不能热更 —— **一半能，客户端那半不能**（2026-09-10 实证）

用户问「只改限购能不能热更」，答案必须**拆成"拦不拦得住"和"显示对不对"两问**，只答一半就是错。

| 维度 | 代码位置 | 数据来自 | 只热更服务端够不够 |
|---|---|---|---|
| **真限购（拦截）** | `GiftMeta.CheckCanBuyGift`（`server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs:1311`，判定在 `:1591` / 连锁全购在 `:1572`） | 服务端 ProtoGen bytes | ✅ **够**。kadmin「热更配置+代码」+ `ReloadGameServer` 即生效 |
| **界面「剩余 N 次」/ 售罄遮罩** | `UIChainPack.ChainItem.cs:92`、`UIChainPack.cs:147/165`、`UIPackCommonPop.cs:433/448`，一律 `leftCount = packCfg.BuyCount - buyCount` | **`packCfg` 来自客户端本地 AB 里的 config bytes** | ❌ **不够**，必须出客户端资源包（见 [[reference_x3_client_resources]]「jolt 导表 ≠ 玩家生效」） |

`buyCount`（已购次数）走 `giftInfo.GetBuyChainCount()` = 服务端实时同步，**只有分母 `BuyCount` 是本地配置** —— 所以窗口期表现是「分母还是旧的、分子是新的」。

### 只热更服务端的窗口期表现（**无资损，别当事故报**）
玩家看到「剩余 5 次」按钮可点 → 点第 2 次 → `CheckCanBuyGift` 返回 `ErrCodeGiftBuyLimit` 弹错误提示。
**不会扣款**：`OnBuyGiftReq`（`GiftMeta.cs:425`）**先** `CheckCanBuyGift` 再拉起商店，errCode≠0 就不进支付流程。
且发货回调 `DeliveryModule.OnDeliveryProductNtf` 只校验 priceId↔cfg 价格绑定、**不再查 BuyCount** ⇒ 已成立的订单不会被卡单。
⇒ 结论：**体验错位，不是资损**。已买过 2 次以上的玩家不回收，只是不能再买。

### ☠ 分叉：配置礼包读本地、运营后台包读服务端下发
`GiftData.cs` 里两条分支**取值源完全不同**，判错会得出反向结论：
```csharp
if (cfgID != 0) {                       // 配置表礼包（我们配的都走这条）
    if (cfg.BuyCount > 0 && !GiftConst.IgnoreBuyLimitCountPackTypes.Contains(cfg.PackType))
        ... purchaseNum >= cfg.BuyCount  // ← 客户端本地配置
} else {                                // cfgID==0 = Ark/运营后台包
    var limitBuyCount = gift.GetLimitBuyCount();   // ← 服务端下发，热更即变
}
```
⇒ 只有**后台下发的包**改限购能纯服务端热更；**配置表礼包不行**。

### 旁证注释（判"谁说了算"的锚）
`ActivityWorldCupGuessCondition.cs:21`：「两包同时可买，互斥为客户端表现，**服务端靠 Pack.BuyCount 限购**」。

---

## 🔎 查漏法：新增付费档必查「同链是否还配了个免费档」（2026-09-10 实证）

周年那批 `$99.99` 特殊投放档，用户只点了 3 个付费档（`207130`/`211120`/`231612`），
按链的 `PackList` 逐档对照 i18n 才发现**每条链其实都新增了两档**——付费档旁边还有配套免费档
（`207131`/`211121`/`231613`），一样缺 `TXT_Pack_Name_*`，上线会显示空白。

**做法**：改/补某条链的某一档时，**拉出该 ChainPack 的完整 `PackList` 逐档查 i18n 覆盖**，
别只按用户点名的 ID 查。X3 的链是「付费档 + 免费档」交替排布的（`免费礼包 / 活动礼包N` 相间），
新增一个付费档几乎必然连带一个免费档。
免费档补名**零翻译风险**：把新 key 并进现有 `cn=免费礼包` 行、或逐字抄同链兄弟档（如 `TXT_Pack_Name_211117`）的 16 语。

## ★礼包链（ChainPack）的结束时间：**两条创建路径，只有一条看 `ChainPack.TimeCycle`**（2026-09-10 读码定论）

`CreateChainGift(giftID, chainPackID, startTime, **endTime**, previewTime, reason, isPackTrigger)` 第 4 参即 endTime，两条路径传的东西完全不同：

**① 活动驱动 —— 挂在 `ActvOnline.ChainPackID` 上的链（节日阶梯礼包都走这条）**
`ActivityMeta.cs:149` / `:2592`，条件 `cfg.ChainPackID > 0`：
```csharp
CreateChainGift(activityId, cfg.ChainPackID, startTime, actvEndShowTime, 0, ACTIVITY_GIFT);
```
`ActivityUtils.GetEndShowTime` = `cfg.MainRankID > 0 && !cfg.NoShowRank ? actvEndTime + ConstCfg.ActvEndShowTime : actvEndTime`
⇒ **无排行榜的活动，礼包链 endTime == 活动 endTime，与活动同生共死；全程不读 `ChainPack.TimeCycle`。**

**② 首包条件触发 —— 不挂活动、靠首包被触发建链**
`GiftMeta.ChainPack.cs:39` → `GetChainPackEndTimeByTimeCycle` → `GiftRepeatTrigger.GetTriggerChainPackExpectedEndMs`，
三级回退：`ChainPack.TimeCycle` → 首包 `Pack.TimeCycleID` → 首包 `TriggerType==1` 的 `TriggerParameter[0]` → 都没有则**默认 7 天**。
`TimeCycle 6001`「礼包-永久」（`DurationType` 空）在这条路上会命中 `DURATION_TYPE_FOREVER` ⇒ `DateTimeOffset.MaxValue`。

### 🔴 约定：**新建 ChainPack 一律不要填 `TimeCycle=6001`**（2026-09-10 用户拍板）
- 节日阶梯礼包全是路径①，那一格是**死配置**，填了不改变任何行为，**只会误导后来人**（我 2026-09-10 就据此误判成 BUG、提了两个 MR `!693`/`!694`，查实后已关闭）。
- 历史遗留的 `706` 马戏装饰 / `700` 深海居所 / `708` 马戏门票 / `709` 周年门票 / `714` 周年装饰**都填着 6001，保持原样别动**（清空同样无收益，还平白制造分支差异）。
- 换皮新建时直接留空即可；`715` 月影华裳留空就是对的，**不存在"漏配"**。
- ⚠️ 真要控礼包链窗口的只有一种情况：链**不挂活动**、靠首包条件触发——那时才需要认真配 TimeCycle，且注意默认值是 7 天（代码注释里的 X3NEW-2730 事故就是按 7 天过期后「已触发」标记残留、链对玩家永久消失）。

### 🪤 判「某 ID 在不在 ProtoGen bytes 里」：数**裸 varint**，别只搜 `08`+varint
`08`+varint 只匹配 field1 编码，map 结构下会漏。正确做法＝把 id 编成 varint 后 **`d.count(v)` 数裸出现次数**，
0 次才是真没有。实证：本地 ActvOnline.bytes 里 `106105` 裸 varint 0 次（真缺），而 `106108` 3 次（在）。

### ★ 通用教训
**读到一个 `GetXxxEndTime` 就当成"所有创建路径通用"是危险的**——同一个实体常有多条创建路径，
改配置前必须先确认**目标场景走的是哪一条**。本次就是只看了路径②的代码，就去改路径①的配置。
