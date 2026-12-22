# 节日折扣券 × 双倍券同类 BUG 排查（客户端 + 配置）

- 范围：Pack.Allowance → PackAllowance、券 1278/1279、CouponRebate、领券活动 AO 103745 / 103746
- 基线：客户端 / 配置 `origin/master@5268732f0b8`，对照 `origin/dev_festival@df5ca9e5ede`（2026-11-24 20:07 拉取）
- 方式：只读，`git show` / `git grep`；宽表按表头英文字段名定位。行号未特别注明的都是 master。
- 两条分支对比：折扣券相关客户端文件 `UIBtnPurchase.CouponToggle.cs / GiftMeta.WebPay.cs / UIGoldBrickShortageDialog.cs / UIChainPack.ChainItem.cs / ActvCouponPacks.cs / UIHelper.Pay.cs / GiftUtils.cs / UIMonopolyPigBanck.cs` 两边 blob 一致。`UIBtnPurchase.cs / GiftMeta.cs / UITokenPayWebSelect.cs` 有差异，但差异只涉及生日 / 累充免费档，跟券无关，所以 df 行号会有偏移。配置里 PackAllowance / Pack 挂券行 / PackPrice / WebPrice / 103745·103746 / 白名单，两边一致。

## 问题表

| 编号 | 风险 | 一句话 | 证据 | 建议 |
|---|---|---|---|---|
| C1 | **P1** | 金砖不足弹窗里还能看到「使用折扣券」勾选框，玩家改勾后**显示价和实扣不一致**：弹窗下单用的是第一次点击时的价格和 useDiscount 快照，没按弹窗里当前的勾选状态走 | `UIGoldBrickShortageDialog.cs:66-100`（ConfirmAction 固定传 `Data.PackPriceId / Data.ExtraInfo`）；`UIBtnPurchase.cs:354-367`、`UIBtnPurchase.CouponToggle.cs:149-198` | 弹窗内隐藏勾选框（直接按快照显示），或 ConfirmAction 改用弹窗按钮自己的 `ExtraInfo` / realPackPrice |
| C2 | P2 | 金砖不足那条路先把券「占用」释放了，弹窗里转现金 / 网页支付时**没有再占回来**；在途期间玩家还能拿同一张券再下一单，或者券在期末被回收，后到的那单就会**已付款、货没发**（服务端按缺券拒发，转钉钉人工处理） | `GiftMeta.cs:186-189, 233-241`；`GiftMeta.WebPay.cs:20`（注释写明调用方要自己补计数）；server `GiftMeta.cs:3027-3037, 1076-1079` | 进 BuyGiftInCashMode 时，如果 `extraInfo.useDiscount` 为真，重新写 `clientGiftId2ItemID`；运营侧准备好期末 + 并发单的人工补单口径 |
| C3 | P2 | 二期新加的 PackAllowance 108 / 109（30% OFF / 25% OFF）**在 Text 表里没有 TXT_PackAllowance_Tag_108 / 109**，$49.99 / $99.99 两档的「xx% OFF」角标不显示 | `git grep PackAllowance_Tag_10[89]` 在 master / df / dev 都是 0 命中；commit `03a4bf9b468` 只加了 PackAllowance 行 | 在 Text__Text.tsv 补 108 / 109（"30% OFF" / "25% OFF"），或者跑一次 i18n |
| C4 | P2 | 勾选框文案「使用{0}」拼上券名后，俄 / 乌 / 法语有 36-37 字符（中文 7 字），而且放在克隆来的单行 AllowanceTip 节点上，**和双倍券俄语溢出是同一类风险**；勾选框位置按 preferredWidth 算，一换行就会偏 | `UIBtnPurchase.CouponToggle.cs:85-138`；Text `Text_Pack_DiscountCoupon_Toggle` 和 `TXT_Item_Name_1278/1279` | 俄语实机看一下链式礼包卡和存钱罐两处；需要的话给 row 加 BestFit / 限宽 |
| C5 | P2 | 用初级券买 $4.99 档时实付 $3.99，**黑五「每日豪礼」（每日买任意 $4.99 及以上）不算完成**；累充按实付计属于既定口径，但每日豪礼的文案和用券场景对不上 | server `GiftMeta.cs:3045-3050`（按实付价位计）、`TriggerMeta.cs:965-978`（只累计不超过实付金额的档位）；AO 103912 / 103911 白名单包含 207104 / 208503 / 3791101 | 二选一并告知客服：①接受，在每日豪礼或券说明里加一句；②$4.99 档不挂券 |
| C6 | P3 | 玩家取消勾选（不用券）后，链式卡和存钱罐上的「20% OFF」角标还在，价格却是原价 | `UIChainPack.ChainItem.cs:232-244`、`UIHelper.Pay.cs:374-391`，都不判断 `IsCouponOptedOut` | 角标改用 `UIBtnPurchase.IsCouponSelected(packId)` 判断 |
| C7 | P3 | iOS 上 117 / 118（$34.99 / $74.99）当作没挂券，**金砖模式也一起被屏蔽**；但 1279 的说明写「25%或30%」，iOS 玩家只能用在 $19.99 那档；Item 表源描述仍是「25%」，和 Text 表不一致 | `GiftUtils.cs:34-53`；`Item__Item.tsv:2860` 对比 Text `TXT_Item_Desc_1279` | Apple 审过后清空集合发 DLC；Item 表源描述同步改成「25%或30%」，防止 i18n 重扫时被改回去 |
| C8 | P3 | 默认勾选：链式礼包必须按顺序买，1279 会先被 $19.99 档用掉（省 $5），轮不到 $49.99 / $99.99（省 $15 / $25）；返券（每用一张返一张，每期上限 10）基本兜住了 | ChainPack 463 / 859 / 3791 的 PackList 顺序；`UIBtnPurchase.CouponToggle.cs:19`（默认勾上） | 设计确认即可，不改 |
| C9 | P3 | 客户端判断能不能用券只看背包数量，不看领券活动是否还开着；活动结束到券被回收之间，券仍然可用 | `GiftMeta.cs:1520-1544`；回收在 server `ActivityMeta.cs:1083 / 3828-3860` | 未核回收时机（在线玩家 / 离线玩家），见 F 节 |
| C10 | P3 | 生产代码里还留着 `[wjh]` 调试日志，每次刷新都打（`UnityEngine.Debug.Log` / `D.I?.InfoFormat`） | `UIChainPack.ChainItem.cs:114,118`、`UIHelper.Pay.cs:377-392` | 顺手删掉 |

**已排除（无风险，或折扣券没有对应坑）**：
- 支付方式浮窗关闭漏发取消：`UITokenPayWebSelect.OnHidden` 只要没确认就调 OnCancel，进而 RemoveClientCount，所有关闭方式都覆盖了，不会锁券。
- extraInfo 被刷新改写：`ReqBuyGift` 入口先 Clone 快照（`GiftMeta.cs:118-120`）。
- 折后价位不存在：PackPrice 和 WebPrice 两边都有 104 / 106 / 109 / 117 / 118。
- 白名单缺漏：黑五累充（100652-100657）、每日豪礼（103911 / 103912）白名单包含所有挂券礼包。
- DoNotRechargePoints 里没有券包（只有 10000 / 10001）。
- 和双倍券叠加：ActvGiftCouponPack.OriginalPackID 与挂 Allowance 的礼包没有交集。
- ItemRecycle 写法 `1278,2100,1279,2100` 是扁平的 int[]，服务端按两个一组读取，结果正确。

---

## A. 能买到挂券礼包的入口：显示和 useDiscount 传递

**挂券礼包全集**（`Pack__Pack.tsv` 的 Allowance 列，两边一致）：

| 礼包 | 原价档 | Allowance → 券 / 折后价 | PackType / 限购 | 所在入口 |
|---|---|---|---|---|
| 207104 / 207106 / 207108 / 207110 / 207112 | 105 / 107 / 111 / 116 / 115 | 105 / 106（1278）→104 / 106；107 / 108 / 109（1279）→109 / 117 / 118 | 11 链式；限购 1,1,1,1,5 | ChainPack 463（大富翁 102815-102818 等，mode 空 → `UIChainPack`） |
| 208503-208507 | 同上 | 同上 | 11；限购 1×4 + 5 | ChainPack 859（挖孔 108501 / 108502，`UIChainPack`） |
| 3791101-3791105 | 同上 | 同上 | 11；限购 1×4 + 5 | ChainPack 3791（老虎机 103791，`UIBtnGift` → `OpenChainPack` → `UIChainPack`） |
| 280002 / 280004 / 280005 | 111 / 116 / 115 | 107 / 108 / 109（1279） | 16；限购为空，ColdTime 24h | ActvVoyage.PiggyBankPackID 1-3 → `UIMonopolyPigBanck`（`UIBtnPurchase.Show`） |
| 130196-130199 | — | 101-104（1277 省省券，不在勾选集合里，老逻辑自动用券） | 1 | 100691 `UIActvSavingCard` |
| 30001 | — | 100（999998 测试券） | 4 | 历史测试行 |

- 上面这些节日券入口最后都落到 `UIBtnPurchase`（`ShowChainPack` / `Show`），由 Refresh 统一处理：算折后价、带上 useDiscount / realPackPrice、显示勾选框（`UIBtnPurchase.cs:319-387`，`UIBtnPurchase.CouponToggle.cs`）。
- 自己拼购买请求、不带券标记的界面（UIMultiTierPack / UIMemoryCardTierPack / UIMemoryPhotoWallPack / UIActvPreorderPack / UIChoiceGiftPack / UICombinationPack / UIDigKeysPack，以及 `ReqBuyGift(id, null)` 那一批）：**目前没有任何挂券礼包落在这些界面**（这三条链的 CustomParameters 都是空的，mode 0；PT30 窗内包不挂券）。这是潜在风险：以后要给这些界面里的包挂券，必须先改界面。**结论：现在无风险。**
- 「显示折后价但按原价扣」只在金砖不足弹窗里出现，见 C1 / B。

## B. 金砖不足 → 支付方式浮窗（现金 / 网页）

链路：`UIBtnPurchase.DoBuy` → `GiftMeta.ReqBuyGift`
1. 先 Clone extraInfo（`GiftMeta.cs:120`）。
2. useDiscount 时写 `clientGiftId2ItemID`，把券占住（`:186-189`）。
3. 金砖不足时：如果能直接跳网页，先走 `TryQuickWebPayForShortage`，**之后马上** RemoveClientCount（`:225-230`）；否则**先 RemoveClientCount** 再弹 `UIGoldBrickShortageDialog`，带上 `PackPriceId = realPackPrice`（折后价）和 `ExtraInfo` 快照（`:233-241`）。
4. 弹窗里点现金购买 → `BuyGiftInCashMode(Data.GiftID, Data.GiftCfgID, Data.PackPriceId, Data.ExtraInfo, …)`（`UIGoldBrickShortageDialog.cs:86-100`）→ 能走网页就弹 `TryShowTokenPayWebSelect`，否则 `DoPlatformPay`。

**C1 触发场景**：弹窗里嵌了一个新的 `UIBtnPurchase`，执行的是 `Show(GiftID)` / `ShowChainPack`。这时券占用已经释放，所以这个按钮重新判断为「持券」，**勾选框也会显示出来**；opt-out 是全局静态集合，勾选状态也会跟过来。
- 情况①：第一次点击时选了不用券，弹窗里玩家又勾上 → 按钮显示折后价，下单仍是 `useDiscount=false`、原价，**多付 $1-$25，券没用上**。
- 情况②：第一次用了券，弹窗里玩家取消勾选 → 弹出确认框选「原价购买」→ 仍按折后价扣钱并扣券。
- 只有金砖模式下余额不足才会碰到。服务端会按订单里的 useDiscount 和 priceId 发货，金额本身是对的，问题是和界面显示不一致，可能引发客诉 / 退款。

**C2 触发场景**：从弹窗转到现金 / 网页后，券在客户端不再算占用。
- (a) 第一单还没到账，玩家又买了另一个挂同种券的礼包 → 客户端会再下一单 useDiscount。
- (b) 第一单在期末回收之后才到账（网页支付、补单延迟）。

服务端发货时缺券：`HandleGiftReward` 返回 `ErrCodeGiftDiscountNumIsNotEnough`（server `GiftMeta.cs:3033-3037`），NotifyDelivery 打钉钉「paid order not fully delivered」（`:1076-1079`），需要人工补单。返券开着的时候，第一单到账会返一张券，(a) 往往能自愈；返券用满 10 次之后，或期末之后就不行了。服务端发货细节由服务端排查确认。

**和双倍券第 1 类对照**：
- 「金砖不足时提前挡住」：折扣券没有前置拦截，弹窗能正常转现金 / 网页，无此问题。
- 「OnCancel 漏发取消导致锁券」：`UITokenPayWebSelect.cs:107-114`（df 在 `:122-129`）的 OnHidden 覆盖了所有关闭方式，进而 `GiftMeta.WebPay.cs:195-199` 的 RemoveClientCount，无此问题。
- PendingPay 二次确认的取消分支也会 RemoveClientCount（`GiftMeta.WebPay.cs:93-98`）。

**第 2 类 SDK 失败**：`DoPlatformPay` 失败回调会 RemoveClientCount（`GiftMeta.WebPay.cs:137-151`），券不会被锁。117 / 118 在 Google 后台是否真的上架了商品 ID：**未核**（不在仓库里）；iOS 已用 `IosPendingDiscountPriceIds` 屏蔽。

## C. 默认勾选和误吃券

- 默认勾选、玩家取消勾选后点购买会再确认一次（`UIBtnPurchase.CouponToggle.cs:165-198`），按钮是「原价购买 / 使用折扣券」。只对 1278 / 1279 生效。1277 省省券维持老逻辑：持券就自动用、不能取消（注释写明是有意的）。
- 低档先吃券：见 C8。返券 `CouponRebate=1,10`（103745 / 103746），每用一次返一张同种券，每人每期最多 10 次（server `GiftMeta.CouponRebate.cs:28-77`），活动期间影响小。
- opt-out 只在本次登录内有效（`UIBtnPurchase.CouponToggle.cs:26-45`），重新登录后恢复默认勾选，这是有意设计。

## D. 展示

- 角标数值和实扣对照：105 / 106「20% OFF」= 3.99/4.99、7.99/9.99 ✓；107「25% OFF」= 14.99/19.99 ✓；108「30% OFF」= 34.99/49.99 ✓；109「25% OFF」= 74.99/99.99 ✓（数值都对）。**108 / 109 缺译文，见 C3。**取消勾选后角标还在，见 C6。
- `Text_Pack_Allowance_UI_Tips` 的「{1}0%」遇到 Discount=750 会显示成「7.50%」。但节日券有勾选框时这条提示会被隐藏（`UIBtnPurchase.CouponToggle.cs:130`），只有 1277 会显示（500 / 400 / 600，结果正常）→ 无风险。
- iOS pending：`GiftUtils.cs:34-53` 只在 `UNITY_IPHONE` 下把 117 / 118 当作没挂券，服务端照常认券；客户端不传 useDiscount，两边一致。问题见 C7。
- 多语言长度（16 语，df 版 Text__Text.tsv）：

| key | 最长 | 语种 |
|---|---|---|
| Toggle 拼上券名 | 37 | ru「Использовать: Премиум-купон на скидку」（ua 36 / fr 36） |
| TXT_Item_Name_1278/1279 | 27 | fr |
| Text_Pack_DiscountCoupon_Btn_Original | 25 | sp |
| Text_Pack_DiscountCoupon_Btn_Use | 18 | ru |
| Text_Pack_DiscountCoupon_Confirm | 123 | id（弹窗，风险低） |
| Text_Pack_DiscountCoupon_ListHeader | 134 | de（含 color 标签） |
| Text_Pack_DiscountCoupon_Countdown | 38 | ru |
| TXT_Item_Desc_1279 | 260 | tr |

所有 key 16 语都不为空。风险最高的是勾选框那一行（C4），需要实机确认。
- 双倍券的「ShopDesc 没接到页面」：折扣券对应的是领券页 ActvDesc，103745 / 103746 都填了 ActvDesc；挂券礼包列表由 `ActvTaskTemplate.CouponPack.cs` 绘制，入口只有「前往」，不直接购买，所以不涉及下单。

## E. 配置

- **折后价位**（`Pack__PackPrice` / `Pack__WebPrice`，master 和 df 一致）：

| ID | Dollar | PackPrice Key | WebPrice |
|---|---|---|---|
| 104 | 399 | gplay.3.99 | web.3.99 |
| 106 | 799 | gplay.7.99 | web.7.99 |
| 109 | 1499 | gplay.14.99 | web.14.99 |
| 117 | 3499 | gplay.34.99 / ios.34.99 | web.34.99 |
| 118 | 7499 | gplay.74.99 / ios.74.99 | web.74.99 |

  客户端按 Dollar 反查网页档位（`GiftMeta.WebPay.cs:313-326`），能找到。
- **挂券映射**：原价档和折后价逐行核对过，全部正确（207104=105→A105(104)、207106=107→A106(106)、207108=111→A107(109)、207110=116→A108(117)、207112=115→A109(118)；208503-208507、3791101-3791105 同构；280002 / 280004 / 280005 = 111 / 116 / 115 → A107 / A108 / A109）。
- **领券活动**：
  - 103745 / 103746：ActvType 5，ContentID 3745 / 3746，TimeController=0（时间由 iGame 定）。备注写的是 11-26~28 / 12-02~04；iGame 实际排期：**未核**。
  - `ItemRecycle=1278,2100,1279,2100`：Reward 2100 = 1 钻 / 张（`Reward__Reward.tsv:31480`），符合抽奖类道具 1 钻的补偿口径。
  - `CouponRebate=1,10`；MailID 101109。
  - 发券：Reward 3745001 / 3745002 / 3745003 各 1 张 1278，3745003 组另含 1 张 1279（`Reward__Reward.tsv:46092-46121`）→ **每期每人初始 3 张 1278 + 1 张 1279**。
- **返券最坏敞口**（每人每期）：初始 4 张 + 返券 10 次 = 最多 14 次折价购买。全部集中在 1279 的 $99.99 档时：11 × $25 + 3 × $2 ≈ **$281 折让**，前提是玩家实付约 $830。
  - $99.99 档的限购够用：207112 / 208507 / 3791105 各限购 5；280005 限购为空，ColdTime 24h，买不买得到取决于存钱罐规则。
  - 这是对付费玩家的折让上限，不是白送，没有投爆风险。两期按 cfg.ID 分别计数，换实例从 0 重新计（server `GiftMeta.CouponRebate.cs:24-50`）。
- **双倍券叠加**：ActvGiftCouponPack.OriginalPackID（19 行，两边一致）和挂券礼包没有交集；两种券的价格修改不会叠在同一单上。
- **累充 / 日报**：黑五白名单包含所有挂券礼包（见问题表下的「已排除」）；DoNotRechargePoints 只有 10000 / 10001。双倍券那种「SKU 不在白名单」的问题这里没有。每日豪礼口径见 C5。
- **两期同券**：1278 / 1279 两期共用，第一期结束时回收，第二期重新发；返券按 cfg.ID 分开计。两期之间（11-28 → 12-02）链式礼包照常在售，但券已经回收，界面会恢复原价，属正常。

## F. 其他同类坑

- C9：客户端 `CheckCanUseDiscount` 不看领券活动是否还在。服务端回收在 `ActivityMeta.cs:1083` 附近（活动结束时，且要求同 cfg 没有其他在跑的实例）。离线玩家什么时候被回收、上线时是否先回收再允许下单：**未核**（需要服务端确认）。如果先下单后回收，就是 C2(b)。
- 客户端 SDK 回调成功、但服务端迟迟不发货时，`clientGiftId2ItemID` 一直留着 → 这张券在客户端显示为「不可用」，直到重连。这和双倍券的「锁券」是同类现象，但重连会重建 GiftMeta，能自愈：P3 / **未核**实机。
- C10 的调试日志。

## 未核清单

1. 117 / 118 在 Google Play 后台是否已上架（仓库里看不到）。
2. 103745 / 103746 在 iGame 的实际起止时间，以及和挖孔 108502（11-20~26）、大富翁、老虎机宿主活动的重叠情况。
3. C4 俄 / 乌 / 法语勾选框的实机表现（AllowanceTip 节点是否 BestFit、有没有限宽）。
4. 离线玩家的券回收时机（C9 / C2(b)）。
5. 103912 每日豪礼任务的具体档位参数：靠 memory（单笔 ≥ $4.99）+ 服务端累计逻辑推断，没找到 3908 对应的任务表行。
