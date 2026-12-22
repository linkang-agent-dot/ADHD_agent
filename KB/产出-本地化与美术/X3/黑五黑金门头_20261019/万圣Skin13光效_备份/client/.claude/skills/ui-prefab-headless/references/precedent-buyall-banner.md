# 一键全购横幅（BuyAll banner）契约

多档位礼包界面底部那条「一键买下全部档位」的横幅。工程内 5 处先例，结构高度同构。

## 0. 先决判据：能不能复用 `UIBtnPurchase`

**看全购走的是哪套机制 —— 这不是取舍，选错会让付费玩家零到账。**

| 全购机制 | 代表界面 | 按钮做法 |
|---|---|---|
| `dailyPackIds`（每日特惠） | `UIRechargeDailyPack` 的 `Root/Middle/BuyAll` | **可复用 `UIBtnPurchase`** —— `SetDailyPackExtraInfo` 是它原生支持的 |
| `isBuyAll`（链式礼包 ChainPack） | `UIMultiTierPack` / `UIMemoryCardTierPack` / `UICombinationPack` / `UIShipPack` | **必须自建** |

链式礼包必须自建的原因有二，缺一都足以否决：

1. **`UIBtnPurchase` 不设 `isBuyAll`** —— 它的 `ShowChainPack` 只写 `ExtraInfo.subChainPackID`。复核：`grep -rn isBuyAll client/Assets/Scripts/UI/Gift/`，应 0 命中。
2. **全购包自身 `Content` 为空，不靠自己发奖** —— 服务端 `GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs` 的 `HandleGiftReward` 里，BuyAll 发奖分支的入口条件是 `extraInfo?.isBuyAll == true`，进去后遍历 `chainCfg.PackList` 逐档 `EndowReward` + `SendUnionGift`，并逐档写 `chainInfo.purchaseNums[packID] = 1`。不带 `isBuyAll` 就落到普通单档路径，取 `CPack.I(buyAllPackID).Content` —— 而它是空的。

   > 实证 2026-08-28：`Pack__Pack.tsv` 里 `401013`（船只技能豪礼全购包）`Price=115`($99.99)、`BuyCount=1`，但 `Content` / `GuildGift` 均为空；各档位 `401001~401004` 才带 `Content=705215~705218`。**玩家付款成功、一件东西不到账。**

**若确需给 `UIBtnPurchase` 补这个能力**，按 `editing-discipline.md` §「给通用组件加新能力」做严格旁路（新增方法、原方法逐字不动）。但先掂量调用面：复核 `grep -rl UIBtnPurchase client/Assets/Scripts --include=*.cs | wc -l` 与引用该 prefab 的 prefab 数（2026-08-28 基线 119 / 57）。另有两处已知副作用：它的累充积分角标 `Integral` 会溢出横幅下沿；`bg/title` 是米白字 + 棕描边，与深色字设计稿不符。

## 1. 节点结构

以 `UICombinationPack` 的 `Animation/BtnBuyAll` 为准，`UIShipPack` 的 `Root/BuyAll` 同构：

```
BuyAll            [TFWImage 横幅底图]                      ← 容器兼底图
├ Txt             [TFWText + BetterOutline]                ← 描述文案，挂 languageKey
├ Discount        [TFWImage img_gift_bg_Discount]          ← 折扣角标（可选，仅部分界面有）
│ └ Num           [TFWText]                                ← 百分比数字
└ BtnBuyAll       [TFWImage + EventTriggerListener + ButtonScale]
  ├ BtnText       [TFWText + ContentSizeFitter]            ← 现价
  │ └ goldbrick   [TFWImage icon_global_gold1]             ← 金砖模式图标，默认隐藏
  └ OriginalPrice                            锚父顶、pivot 居中，浮在按钮上沿外侧
    └ Txt         [TFWText + ContentSizeFitter]            ← 划线原价
      ├ goldbrick [TFWImage icon_global_gold1]             ← 默认隐藏
      └ Img       [TFWImage]  锚 (0,0.5)-(1,0.5) 横向 stretch  ← 删除线
```

**删除线两种实现，按美术给没给切图选**：

- 纯色 Image（`sprite=null` + `color` 设红）—— `UICombinationPack` / `UIRechargeDailyPack` 用这种
- `img_gift_line` 贴图（图本身就是 `#DB3A3D` 红，`color` 保持白）—— `UIBtnPurchase` 的 `line` / `Allowance/line` 用这种

两者都靠 `Img` 横向 stretch 跟随 `Txt` 被 `ContentSizeFitter` 收紧后的宽度，`sizeDelta.x` 填「比文字宽出多少」。

## 2. 数据来源

| 元素 | 取值 |
|---|---|
| 全购包 ID | `chainCfg.CustomParameters[1]`（`[0]` 是 chain mode） |
| 现价 | `UIHelper.GetGiftFormattedPriceByPrice(buyAllCfg.UseGem, buyAllCfg.GemPrice, buyAllCfg.Price)` |
| 划线原价 | 各**付费**档 `CPackPrice.I(packCfg.Price).Dollar` 求和，金砖模式走 `UIHelper.ThreeDigitsCommaSeparated` |
| 折扣角标 | `buyAllCfg.Tag`（字符串，形如 `1040%`） |
| 按钮文案 | `Text_multi_tier_buy_all` / `Text_TierBuy_BuyAll`（含 `{0}` 价格占位）；若设计稿按钮上只有价格，直接赋价格串 |
| 描述文案 | `Text_Daily_Pack_Buy_All_Tip` = 「一键购买所有礼包，可享受更大优惠！」/「Buy all the packs with one tap for better discounts!」 |
| 单买拦截文案 | `Text_multi_tier_buy_confirm` |
| 下单 | `new BuyGiftExtraInfo { subChainPackID = buyAllPackID, isBuyAll = true }` → `ReqBuyGift(giftInfo.ID, extraInfo, cb)` |

> `subChainPackID` 与 `isBuyAll` **要一起传，不冗余**：服务端 `OnBuyGiftReq` 里两者是 `if/else if` 互斥（前者定扣款用哪个包的价），而 `HandleGiftReward` 里 `isBuyAll` 是独立判定（定发奖路径）。

## 3. 显隐与已购口径

**可用性 = 任一付费档均未购买**，一旦买了任意单档就隐藏整条横幅（全购包与单档二选一）。

判定口径两种，择一但要全界面一致：

- `giftInfo.GetBuyChainCount(packID) > 0` —— `UICombinationPack` 用，读 `chainInfo.purchaseNums`
- `GiftMeta.GetGiftPurchaseNum(giftID, new BuyGiftExtraInfo { subChainPackID = packID }) > 0` —— **更严**，额外算上 `clientBuyCount` 客户端预记账，购买请求发出后立即反映，可防重复下单。`UIBtnPurchase` 内部即用此口径

全购成功后无需客户端手动置位：服务端在 BuyAll 分支里已逐档写 `purchaseNums[packID] = 1`，`BuyGiftSuccess` 事件回来重刷一次，横幅自然隐藏。

**单档购买要拦一道**：全购仍可用时点单档，等于放弃全购优惠，先弹确认。做法是把回调交给 `UIBtnPurchase.ConfirmAction`（签名 `Action<Action>`，参数是「继续购买」的实际动作）。

## 4. 档位限购文本的口径陷阱

`UIHelper.SetPackBasicInfo` 的 `leftCountText` 分支内部走 `GetGiftPurchaseNum(packID)` —— **把 packID 当 giftID 用**。链式礼包的购买次数记在 `chainGift.extraInfo.chainInfo.purchaseNums[packID]`，那个口径下恒取到 0，剩余次数会一直显示满。

链式档位刷新时**不要传 `leftCountText`**，改为自己算：

```csharp
var bought = G.Player.GetMeta<GiftMeta>()
    .GetGiftPurchaseNum(giftInfo.ID, new BuyGiftExtraInfo { subChainPackID = packID });
mTFWTextLimit.text = LocalizationMgr.Format("Text_Pack_Limit", Mathf.Max(0, packCfg.BuyCount - bought));
```

## 5. 各界面差异（同构之外的部分）

| | UIMultiTierPack | UIMemoryCardTierPack | UICombinationPack | UIShipPack |
|---|---|---|---|---|
| 可用性判据 | `scrollIndex == 0` | `!anyPaidBought` | `!anyBought` | `!IsAnyTierBought()` |
| 折扣角标 | 无 | 无 | 有 | 有 |
| 隐藏时补偿布局 | — | `ApplyContentRect` 把列表延伸吃掉空位、并关掉底部橙台 | — | 横幅在 `Root` 外侧，隐藏后不留空档，无需补偿 |

`UIMemoryCardTierPack` 那条补偿值得留意：**横幅若嵌在面板内部，隐藏后会留一条空 bar**，要么延伸相邻区块、要么连底板一起藏。
