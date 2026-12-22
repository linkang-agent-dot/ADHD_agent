# 黑五省省卡 · 客户端实现设计

> 实证基准日 **2026-11-03**。方案总览见 [00-Overview.md](00-Overview.md)，服务端见 [01-Implementation-Server.md](01-Implementation-Server.md)。
> 高频变动文件只写符号名。

## 1. 新界面 `UIActvSavingCard`

### 1.1 挂载方式

- 活动行配 `ActvType=5` + `UIOverride=UIActvSavingCard`。`ActivityMeta.GetActivityUIType` → `ResolveUIOverrideType` 用 `typeof(ActivityMeta).Assembly.GetType("UI." + cfg.UIOverride)` 反射取类型，所以类必须在命名空间 `UI` 下、与 `ActivityMeta` 同程序集；找不到类型会报 Error 并回退默认界面。
- 类签名照先例 `UIActvCumRecharge`：`public partial class UIActvSavingCard : UIBase<UIActivityData>`，`[UIDescribe(assetPath: "Assets/Res/UI/Prefab/Activity/UIActvSavingCard.prefab", layer: nameof(UILayer.Window), ...)]` 由生成代码 `Auto_UIActvSavingCard.cs` 提供。
- prefab 用 `ui-prefab-headless` skill 无头制作（WSGen 生成 `Auto_` 文件）；改完按「改完 UI prefab 自己截图看」流程用 UIPrefabShot 自查。

### 1.2 界面结构（对位 P2 `UIActivityBlackFiveSavingCardModule`）

| 区域 | 内容 | 数据来源 |
|---|---|---|
| 顶部 | 活动标题、倒计时、规则按钮 | `ActvOnline.ActvName / ActvRule`，活动 `endTime` |
| 省省卡 | 卡图、`UIBtnPurchase`（卡）、已购勾选 | 卡 gift（见 §1.3）；已购 = `purchaseNum >= BuyCount` |
| 4 个礼包格 | 图标 / 内容预览、`UIBtnPurchase`（自带原价划线 + 折扣价 + 「拥有X，可N折购买Y」提示）、已购态、右上角折扣角标（见 §3.4） | 礼包 gift；角标按 `PackAllowance.Discount` |
| 阶段奖励 | 进度条 + 3 档奖励（1/3/4 个），可领时点击领取 | `ActivityMeta.GetSubActivityData` |

`UIBtnPurchase.Refresh` 已内置折扣表现：`Pack.Allowance > 0` 且 `GiftMeta.CheckCanUseDiscount` 通过时，把 `ExtraInfo.useDiscount` 置 true、价格换成 `PackAllowance.Price`，并显示 `mGoAllowance`（原价 / 折扣价 / `Text_Pack_Allowance_UI_Tips`）。**新界面不需要自己算价格**，只要每个礼包格用 `UIBtnPurchase.Show(giftId)`。

### 1.3 识别卡与礼包

- 礼包列表 = 本活动 `CActvOnline.I(cfgId).ActivityBoundPacks`。
- **卡 = 其中 `Allowance == 0` 的那个，其余 = 可折扣礼包**（与服务端 904 计数口径一致，见 01 §S1）。界面初始化时断言「恰好 1 张卡、4 个礼包」，不符时 `D.I?.Error` 并隐藏异常格，避免配错时静默错位。
- `giftId = cfgID`：服务端 `GiftMeta.CreateActivityBoundGift` 以 `CreateGift(packCfgID, packCfgID, ...)` 建实例。客户端用 `GiftMeta.GetGiftInfoByID(cfgID)` 取 `purchaseNum`。
- 显示过滤沿用 `GiftMeta.CheckCanShowGift`、可买判断沿用 `GiftMeta.CheckCanBuyGift`（两者都已包含「活动绑定礼包仅活动开启时可见 / 可买」门控）。

### 1.4 未买卡时原价购买的二次确认（P2 `UIBlackFiveDiscountCardConfirm`）

用 `UIBtnPurchase.ConfirmAction`（购买前拦截，传入的 `Action` 为实际购买）。先例：`UIActvKvkSupply.ConfirmSingleBuy`、`UIActvBattlePassPop`。

```csharp
packBtn.ConfirmAction = proceed =>
{
    // 已能用折扣（持券）或卡已买 → 直接买
    if (G.Player.GetMeta<GiftMeta>().CheckCanUseDiscount(packCfgId) == ErrCodeCommon.ErrCodeSuccess || IsCardBought())
    {
        proceed();
        return;
    }

    UIHelper.ShowMsgBoxOptions("", LocalizationMgr.Format("Text_SavingCard_BuyOriginConfirm", cardName), proceed);
};
```

- `ShowMsgBoxOptions(string title, string content, Action sure, ...)` 定义在 `client/Assets/Scripts/UI/Tools/UIHelper.MsgBox.cs`。
- 「卡已买但券用完」不弹（只会出现在全部礼包都买完之后，按钮本身已是售罄态）。
- 卡按钮不挂 `ConfirmAction`。

### 1.5 刷新时机（隐藏路径，必须处理）

| 事件 | 不处理的后果 | 处理 |
|---|---|---|
| 买卡后券到账 | `UIBtnPurchase.OnItemBought` 只在被买礼包**配了 Allowance** 时广播 `TEventType.ForceRefreshGiftPrice`；卡不配 Allowance → 其他 4 个按钮**不刷新**，仍显示原价，要关掉重开界面才变折扣价 | 注册 `TEventType.OnStorageChanged`（`StorageMeta.OnUpdateItemsNtf` 广播，参数为变化的 itemCfgID 集合 `HashSet<int>`），集合含券 ID 时 `EventMgr.I.FireEvent(TEventType.ForceRefreshGiftPrice)` 并刷新卡的已购态 |
| 真机 IAP 的 SDK 回调与 `UpdateItemsNtf` 先后 | **未实证**：两者到达顺序未核；若回调先到，回调里刷新拿到的是旧券数 | 同上，以 `OnStorageChanged` 为准，不依赖购买回调 |
| 折扣购买后券减少 | — | `UIBtnPurchase` 已自行广播 `ForceRefreshGiftPrice`（被买礼包配了 Allowance） |
| 阶段任务进度变化 / 领奖 | 进度条不动 | 注册 `TEventType.OnRefreshSubActivityUI`（先例 `UIActvCumRecharge.RegisterEvent`），按 activityId 过滤后重取 `GetSubActivityData` |
| 余券被回收 / 活动结束 | 界面停留时仍显示可买 | `OnStorageChanged` 会让价格回到原价；此时购买会被服务端时间门控拒绝。**未实证（运行时）**：活动结束时已打开的界面是否被活动框架关闭，开发时确认，不关则界面自行按 `endTime` 置灰 |

### 1.6 阶段奖励领取

照 `UIActvCumRecharge.OnBtnClaimTrigger`：先用 `UIHelper.GetActivityRewardState(data) == RewardState.Available` 判可领，再调 `G.Player.GetMeta<ActivityMeta>().ReceiveActivityReward(activityId, subActivityId)`，失败 `UIHelper.PopErrCodeTips(errCode)`。该先例领取成功后界面只刷新进度、不自己弹奖励；**未实证（运行时）**：奖励展示是否由通用发奖弹窗（`AIDocs/x3-frameworks/endow-reward-auto-popup.md`）自动完成，开发时进游戏确认。

### 1.7 红点

阶段奖励可领红点走 ActvType=5 的通用活动红点，与界面类无关（`UIOverride` 先例 `100660` 同样依赖它）。**未实证（运行时）**：本会话未在游戏内确认 `UIOverride` 活动的入口红点表现。

## 2. 文本与美术

| 项 | 键 / 资源 | 说明 |
|---|---|---|
| 活动名 / 描述 | `ActvOnline.ActvName / ActvDesc` | 走 `Text__Text.tsv` |
| 规则 | `ActvOnline.ActvRule` → `RuleTips` | 按 [00 §4 D5](00-Overview.md) 写真实折扣 |
| 原价确认 | `Text_SavingCard_BuyOriginConfirm`（新） | 「您还未购买{0}，确定要以原价购买吗？」（`{0}` 传 `LocalizationMgr.Get(卡.Name)`） |
| 阶段区 | `Text_SavingCard_StageTitle` / `Text_SavingCard_StageProgress` / `Text_SavingCard_StageNeed`（新） | 标题「购买活动礼包，领取额外奖励」、右上「已购买礼包：{0}/{1}」、每档「{0}个礼包」 |
| 礼包名 / 描述 / 标签 | `Pack.Name / Desc / Tag` | 显示值取自 `Text__Text.tsv` 的 `TXT_Pack_Name_<ID>` / `TXT_Pack_Tag_<ID>` 等行（先例 `grep -n "TXT_Pack_.*_130192" gdconfig/tsv/i18n/Text__Text.tsv`），只改 Pack 表的列不生效 |
| 券道具 | `Item.Name / Desc` | 券名会出现在 `Text_Pack_Allowance_UI_Tips` 的 `{0}` |
| 折扣角标 | `PackAllowance.Discount`（不是 `Tag`） | 本界面角标显示 `-N%`，纯数字无需多语言（§3.4）；X3 通用的 `SetPackBasic` 是拿 `PackAllowance.Tag` 替换 `Pack.Tag`（返利比，如 1000%），本界面没走那套 |
| 活动图标 / 背景 | `ActvOnline.ActvIcon / ActvImg` | 配置驱动，需注册 DK |
| 界面内装饰 | prefab 直接引用图集 | 静态装饰不做 DK |

多语言补齐走 `x3-translation-automatic` skill。

## 3. 实现记录（2026-11-03）

### 3.1 节点结构

`UIActvSavingCard/Root/Animation/` 下（底边锚定，y 为距画布下沿；画布 1080×1920）：

| 节点 | 位置 / 尺寸 | 说明 |
|---|---|---|
| `Mask` / `BG` / `Fade` / `Top` | — | `Mask` 全屏暗底；`BG` 顶对齐 1080×1000，运行时按 `ActvImg` 换图；`Top` 沿用魔海补给的标题 / 倒计时 / 描述，描述框压到 90 高；`Top/BtnRule` 规则按钮 |
| `Card` | 中心 y=1440，1000×170 | `Icon`（券图标，运行时按 `Item.DK_Icon`）、`Name`、`Desc`、`UIBtnPurchase` |
| `Packs/Pack1~4` | 2×2，每格 490×390，容器中心 y=935 | `Name`、`Rewards`（HLG + 一个 `UIItemTemplate` 模板，`ChildGroupController` 按奖励克隆）、`UIBtnPurchase`（格内 y=-88） |
| `Stage` | 中心 y=345，1000×340 | `Title`、`Progress`、`Stage1~3`（`Label` / `Rewards` / `BtnClaim` / `Claimed`） |

**`UIBtnPurchase` 的两个外挂浮层决定了格子高度**（读 `Assets/Res/UI/Prefab/Button/UIBtnPurchase.prefab`）：折扣提示 `UIBtnCurrency/bg/Allowance/AllowanceTip`（428×51）在按钮中心**上方约 75**，累充积分气泡 `UIBtnCurrency/Integral`（约 66 高）在按钮中心**下方约 60**。礼包格必须在按钮上方留出提示行、下方留出气泡，否则提示压住奖励行、气泡出格（首版 340 高的格子两处都撞了）。

### 3.2 prefab 生成方式

- 用临时脚手架 `client/Assets/_SCGen/Editor/` 生成：`UIActvSavingCardBuilder.BuildAll` 以 `UIActvKvkSupply.prefab` 为底 `CopyAsset` 出新 prefab（保留根节点 `Canvas` / `UIConfig` / `UIAnimation` 与 `BG` / `Fade` / `Top`），删掉其余节点后新建卡 / 礼包格 / 阶段区；`UIActvSavingCardSaveDataBuilder.SaveDataAndGeneCode` 生成 UISaveData（41 个导出节点，Id `1382725261` = `h("Actv/UIActvSavingCard")`）并 codegen `Auto_UIActvSavingCard.cs`。
- 本分支 worktree 没有 Unity 工程缓存，生成是在用户主工作区已打开的 Editor 里做的：只注入本功能新文件 → 编译 → 生成 → 截图 → 产物拷回 worktree → 删掉主工作区里注入的文件。
- `WndMgr` 的 `Identifier → Type` 映射没跑全工程扫描 `AutoScan.AutoScanner.ScanAndGen`，而是在 `Assets/Scripts/AutoScan/UITypeAutoRegisterGen.cs` 按名字序手加了 `{1382725261, typeof(UI.UIActvSavingCard)}`。以后有人跑 `ScanAndGen`，结果应包含同一行。
- 自审：`check_prefab_visual.py` 机检 58 个节点无发现；两种状态（已买卡 / 未买卡）的静态截图已人工过清单（图标语义、冗余、层级、留白）。静态图看不到的：领取按钮置灰、红点、真实奖励图标与价格（运行时由配置与服务端数据填）。

### 3.3 运行时验证

已在主工作区本地服 + Editor Play 模式跑完，结果见 [05](05-test-run-20261103.md)。

### 3.4 黑金换皮 + 折扣角标（2026-11-04）

首版格子用 `CommonNew/img_ledger_bg_taizhangliebiao2/3/5`（米黄台账底），观感偏朴素。对照 `UIBlackGoldSkinPack`（黑金至尊礼包）、`UIActvGuildStrongerPack`、`UIChainPack` 出了两版（A 橙色标准礼包格 `Pack/img_gift_bg_9_1`、B 黑金），用户选 B。

| 节点 | 改动 |
|---|---|
| `Card/Bg`、`Packs/Pack1~4/Bg`、`Stage/Bg` | 换成 `CardBookFestival/festival_cover_bg`（376×480，自带 60px 九宫格，Sliced）。该图四周有透明边（左 16 / 下 31 / 右 16 / 上 29 px），`Bg` 的 offset 向外扩同样距离，让金框贴齐格子边；不扩的话标题会压在上边框上、卡片描述第二行出框 |
| 标题类文字（卡名、礼包名、阶段标题、进度） | 金色 `(1, 0.85, 0.5)` + `BetterOutline` 深棕描边 |
| 说明类文字（卡描述、阶段档位） | 米白 `(0.93, 0.86, 0.72)`；「已领取」改亮绿 `(0.62, 0.9, 0.45)` |
| 新增 `Packs/PackN/DiscountTag`（+ `Txt`） | 右上角红色角标 `Pack/img_gift_bg_Discount`，104×104、旋转 -12°，prefab 里默认隐藏 |

角标逻辑（`UIActvSavingCard.RefreshDiscountTag`）：`PackAllowance.Discount` 是折后价的千分比（400 = 4 折），显示 `-{100 - Discount/10}%`；礼包买满（`IsBought`）后隐藏。随 `RefreshPacks` 刷新，买完礼包的 `BuyGiftSuccess` 会带着刷新。

做法：临时脚手架 `client/Assets/_SCVariant/Editor/SCVariantBuilder`，`Build(A|B)` 只写副本 prefab 供截图对比，`ApplyToSource("B")` 改正式 prefab，`SaveDataAndGeneCode` 在 UISaveData 追加 8 条导出（`GoPackTag1~4`、`TFWTextPackTag1~4`，共 49 条）并 codegen（`Auto_` 只多出新字段）。改完 `check_savedata_paths.py UIActvSavingCard` 一致 44 / 不一致 0。

运行时：开活动后 4 个角标为 -60% / -50% / -40% / -40%（对应 PackAllowance 101~104）；原价买下钥匙礼包后它的角标消失、显示「已购买」。截图 `D:/X3/uishots/sc_test/30_restyle_no_card.png`、`31_restyle_pack3_bought.png`（仓库外）。

### 3.5 卡 / 阶段区分层 + 换黑五背景（2026-11-04）

用户反馈：卡、阶段区与 4 个礼包格同一张框，看不出层级。脚手架加了变体 C（= B + `ApplyTiers`），已 `ApplyToSource("C")`：

| 区域 | 改动 |
|---|---|
| `Card` | 1000×170 → 1000×205（中心 y 1440 → 1452），`Bg` 换 `CardBookFestival/festival_daily_blackgold_panel`（1000×205，Simple + preserveAspect，按原比例不变形）。按原图测得金盾中心约 (-382, 7)、右侧金色按钮槽连外沿约 272×76、中心 (332, -21.5)：`Icon` 移到 (-382, 6) 118×118，`Name` / `Desc` 起点移到 x=-232（`Desc` 宽 405），`UIBtnPurchase` 移到 (332, -21.5)，与按钮槽同心（按钮 280×86 正好整个盖住；首版放在 -12，槽的下沿和金边露出来，看着像两层按钮叠在一起）。未买卡时按钮下方的累充积分气泡仍在卡内 |
| `Stage/Bg` | 换 `CardBookFestival/festival_daily_blackgold_rect`（暖棕渐变金边；该图是 Multiple 模式，子图 1819×401、border 64、PPU 180，Sliced 显示边约 36px）。`Title` / `Progress` 往里收到 x=±58、y=-28，避开四角花纹 |
| `BG` | 静态图同步成 `ActivityImg_Download/img_Activity_bf_bg_17`，运行时仍按 `ActvImg` 换，只是避免加载前闪一帧旧图 |

原价确认文案 `Text_SavingCard_BuyOriginConfirm` 里「原价」的高亮色由 `#F6F155`（浅黄，压在确认弹窗的米黄底上几乎看不见）改为深红 `#C0221A`，16 种语言同步（随 `6d640db5ac0` 入库）。

背景：`ActvOnline` 100691 的 `ActvImg` 由 `DK_img_Activity_bf_bg_14`（秋日集市，有火鸡）改为 `DK_img_Activity_bf_bg_17`（黑金礼盒塔，随 `b13f5c27837` 入库）。两者都是已注册、黑五累充等在用的 DK，不新增资源、DK 白名单不变；`bf_bg_14` 仍被黑五累充 100652 / 战令 102267 使用，不受影响。
