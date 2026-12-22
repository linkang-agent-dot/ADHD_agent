# 折扣券（Pack.Allowance / 券 1278·1279 / CouponRebate）服务端支付发货链：双倍券同类 BUG 排查

- 只读审查，基准 `origin/master@5268732f0b8`（GiftMeta.cs 最后改动 `ef0cec59326`，2026-11-24）。行号均为该版本 `git show` 实看。
- 分支差异：`origin/dev_festival` 与 master 在 GiftMeta.cs / GiftMeta.CouponRebate.cs / DeliveryModule.cs 上只差 +8 行生日豪礼钩子（与券无关），结论同样适用。`origin/dev` 缺 `ResolveBuyReqCfgID`（团购成就档修复未进 dev），`origin/dev_festival_11` 没有 CouponRebate.cs、GiftMeta.cs 差 684 行（老代码）。**线上实际部署的是哪个分支、哪个版本：未核**。
- 配置事实（master 与 dev_festival 相同）：Pack 表 23 行配了 Allowance；其中 **22 行（全部真折扣券礼包 207104~207112、208503~208507、3791101~105、280002/4/5，以及黑五省省卡 130196~130199）都在 `ActvServerRechargeBargainScore` 计分白名单里**，联盟团购计分表没有重合；没有成就礼包、储蓄罐、许愿池类型。PackAllowance 105~109 的折后价位 104/106/109/117/118 在 PackPrice、WebPrice 里都有。券宿主活动 ActvOnline 103745 / 103746：`CouponRebate=1,10`，`ItemRecycle=1278,2100,1279,2100`。

## 问题表

| 编号 | 等级 | 一句话 | 证据 | 建议 |
|---|---|---|---|---|
| D1 | P1 | 已付款的现金单或网页单晚到时，如果券已经没了，服务端**拒绝发货（钱已收）**，只发一条钉钉告警转人工，但客户端照样收到「购买成功」；平台重推又会被订单去重挡掉，系统不会自动恢复 | GiftMeta.cs:3027-3036（缺券直接返回 1010042）、:1076-1080（钉钉告警）、:1082-1089（失败也发 BuyGiftSuccessNtf）；网页补款路径先扣金砖再发货：:981-988；DeliveryModule.cs:301-307（DuplicateKey 时回 repeated order） | 已付款单缺券时改为「照发 + 钉钉记券欠账（按余额封顶扣回）」，或者至少失败时不发 BuyGiftSuccessNtf；需要一张缺券拒发单的人工处理 SOP |
| D2 | P1 | 服务器团购计分窗口内，D1 的缺券单走可靠事务：抛异常后回滚，**每 5 秒重试一次**，期间不发钉钉，直到计分窗口结束才落回普通路径，拒发并告警；在这期间玩家新拿到的券会被这张旧单吃掉 | 22 个折扣礼包在计分白名单里（见上面的配置事实）；ServerRechargeBargain.cs:42-62；PayMeta.UnionRechargeBargain.cs:8-20、38-42；GiftMeta.cs:1060-1062（团购作用域内抛异常）；UnionRechargeBargain.Payment.cs:131-169（journal 回滚）；MessageMeta.cs:188-218（异常时保留并 5 秒重试） | 缺券时不要抛异常让事务挂着，按 D1 的方案处理后正常提交；同时把「Persistent reliable message failed」接入钉钉 |
| D3 | P2 | 团购计分按 PackId 的 ScorePerUnit（原价档）计，不看这单有没有用券；累充、单笔档、积分 900 却按实付价位计（11-17 改过）。两套口径不一致，用券买 $99.99 包实付 $74.99，团购仍记 25000 分 | ServerRechargeBargain.cs:516-528（`score = ScorePerUnit * quantity`）；GiftMeta.cs:3263-3275（ResolvePaidPriceId） | 请策划确认团购分是否应该按实付计；如果要按实付，在 QueueServer/UnionRechargeBargainScores 里按 useDiscount 换算 |
| D4 | P2 | 现金和网页到账时，**不校验实付价位是否等于折后价位**：DeliveryModule 的价格绑定只打 Info 日志，并且对 useDiscount 豁免；发货侧只告警「欠付」，不拒发。另外累充积分取的是客户端带来的 `extraInfo.realPackPrice`，不是 `ntf.priceId`。改包后可以「useDiscount + 任意低价位」买折扣包（只扣 1 张券），或者虚报 realPackPrice 刷累充积分（这一点所有带 realPackPrice 的礼包都受影响） | DeliveryModule.cs:244-262（拒单代码已注释，只打 Info）；GiftMeta.cs:2319-2350（WarnIfDeliveryUnderpaid 只告警）；:3046、:3263-3268（realPackPrice 优先）；现金路径不经过 CheckCanBuyGift（:2198 的价位校验只在 BuyGiftReq 路径生效） | ResolvePaidPriceId 在现金/网页到账时改用 `ntf.priceId`（实付）；useDiscount 单实付低于折后价时至少不扣券并钉钉告警 |
| D5 | P3 | 退款时不收回 CouponRebate 返的券，不回退返券计数，用掉的券也不还。「用券买 → 得返券 → 退款」能净得 1 张券（每期最多 10 次） | PayMeta.Refund.cs:151 起 ComputeAndRecycleRefund 只回收 cfg.Content 和类型特例，没有任何券逻辑；CouponRebate.cs:61-68 | 退款时如果订单带 useDiscount，把返券计入 deduct（按余额封顶） |
| D6 | P3 | 先扣券再发货：AddGiftReward 失败时券已扣、不退，也不返券 | GiftMeta.cs:3027-3039 先扣券；:3096-3117 发奖失败后直接 return | 发奖失败时补回券或者告警 |
| D7 | P3 | 金砖直购时如果 useDiscount=true 但 realPackPrice 为空：按**原价**扣金砖，同时扣券，累充按折后价记。目前客户端总会带 realPackPrice，只有老包或改包会触发 | GiftMeta.cs:636-641（realPackPrice 为空时回落 cfg.Price）、:675、:3039、:3270-3272；UIBtnPurchase.cs:375-386 | CheckCanBuyGift 里 useDiscount=true 且 realPackPrice 为空时，补成折后价或者拒绝 |
| D8 | P3 | 配置防线不足：Allowance 指向不存在的 PackAllowance 会抛空引用；折后价位不在 PackPrice 时，公开环境的非金砖本地请求不会被现金守卫拦住，而 ApplyBuyGift 把 priceCfg 为 null 当成**免费**发货，金砖模式则抛空引用。目前配置是齐的 | GiftMeta.cs:1602-1603、:2293-2296（`Dollar ?? 0`）、:643 和 :661-664、:2280 | 导表加校验：Pack.Allowance → PackAllowance → PackPrice/WebPrice/IOSKey 全链存在 |
| D9 | P3 | iOS 117/118 pending 只在客户端屏蔽（`#if UNITY_IPHONE`），服务端照常认券，所以服务端没有风险；但 iOS **金砖模式**（不走 Apple IAP）的玩家也被屏蔽用券，属于过度拦截 | GiftUtils.cs:34-52 | 客户端在金砖模式下不套用 pending 屏蔽；Apple 审过后清空集合并发 DLC |
| D10 | P3 / 未核 | 用券后实付掉档（$4.99→$3.99），单笔档 903 和每日豪礼 901（≥$4.99）不再达标，可能引发和双倍券 #5 同类的「为什么没算」争议。这是 11-17「按实付」的设计结果；901 的判定代码本次未核 | GiftMeta.cs:3046；TriggerMeta.TriggerRechargePointCount（903 按实付 dollar 落档） | 跟策划确认后写进 What's New 或客服口径 |

无风险的项（逐条证据见下文）：1010019 余额预检误拦、1010010 现金守卫误拦、预约锁券或券被占、团购接管时 actualPackId 取错（#4 同类）、赠送用券、重放导致重复扣券或重复返券、CouponRebate 刷券循环与上限≤0 的语义。

---

## a. 各支付入口带券能否走通、价格是否一致

| 入口 | 结论 | 证据 |
|---|---|---|
| 金砖直扣（BuyGiftReq） | 无风险（D7 例外） | OnBuyGiftReq（GiftMeta.cs:529-546）→ ApplyBuyGift：cfgID 由 `ResolveBuyReqCfgID` 解析（:590），CheckCanBuyGift 在 :1820-1828 校验持券，在 :2196-2201 校验 `realPackPrice == GetExpectedPackPrice`（用券时等于 PackAllowance.Price，:2356-2368），在 :2262-2287 用 realPackPrice（折后价）校验金砖余额；扣金砖按 realPackPrice（:636-675），扣券在 :3039。整个过程在同一帧同步完成，没有竞态 |
| 金砖不足 → 网页补款 | 价格一致；缺券时见 D1 | HandleWebGiftPaySuccess（PayMeta.GoldBrick.cs:93-128）：先加 WebPrice.Num 的金砖，再调 NotifyDeliveryGiftByGoldBrick 按 ntf.priceId 扣 Dollar（GiftMeta.cs:955-988），然后 NotifyDeliveryGift → HandleGiftReward 扣券。WebPrice 有 117/118（3675/7875 金砖）。DeliveryModule 对 WebPrice 商品跳过金额校验（DeliveryModule.cs:178-181） |
| 金砖不足 → 现金 SDK 回退 / 纯现金 SDK | 走通；不预检；到账后的问题见 D1、D4 | 现金单付款前不经过服务端（没有 Prepare，没有 CheckCanBuyGift），到账走 OnDeliveryProductNtfAsync（PayMeta.cs:378-396）→ NotifyDeliveryGift。RestoreLostDiscountFlag（GiftMeta.cs:2298-2316）兜底「付了折后价但丢了 useDiscount」：持券就补标记、补扣券 |
| 团购接管（服务器/联盟团购） | 透传正确（#4 不适用）；缺券时见 D2；计分口径见 D3 | 本地：UnionRechargeBargain.Payment.cs:35-61 用 `ResolveBuyReqCfgID`（与 ApplyBuyGift 同口径，ef0cec59326 已修 subChain / 成就档 / 全购），`req.extarInfo` 原样传给 CheckCanBuyGift 和 apply，useDiscount 不丢。现金：:22-33 用 `ResolveDeliveryCfgID`，apply = ApplyDeliveryProduct(ntf)，extarInfo 原样传。22 个折扣包里没有成就礼包，dev 分支缺这个修复也不影响折扣包 |
| 连锁子档 | 无风险 | CheckCanUseDiscount 按 subChainPackID（作为 cfgID）查 Allowance，发货 HandleGiftReward 在 :2972-2979 也换成 subChainPackID 后再 GetDiscountItemId（:3030），两边口径一致 |
| 存钱罐 / 许愿池 / 成就子档 | 不适用 | 配了 Allowance 的礼包没有这些类型（PackType 只有 1/4/11/16） |
| 赠送（beGiftPlayerID） | 无风险 | BuyGiftReq 路径 CheckCanUseDiscount 拒绝赠送用券（:1588-1593）；RestoreLostDiscountFlag 排除赠送（:2302）。现金路径如果改包带 useDiscount+赠送，会扣券并赠出、但不返券（:3053-3064 赠送分支不调 TryRebateDiscountCoupon）。可赠且配了 Allowance 的只有 30001（Allowance=100，券 999998 是测试行），实际影响为零 |

## b. 下单到发货之间券没了

- 结论：**有风险（D1 / D2）**。
- 服务端不做预约：`GetUsedItemCount` 读的是 `Data.clientGiftId2ItemID`（GiftMeta.cs:1615-1618），而这个字典在服务端从不写入（全仓 grep 只有这一处读），并且是 `[BsonIgnore]`（GiftData.cs:69），所以服务端恒为 0。只有客户端在下单时写本地锁（client GiftMeta.cs:186-189），这个锁不落盘，冷启动后就没了。
- 发货时（HandleGiftReward，GiftMeta.cs:3027-3036）：`useDiscount && 券数<1` → 返回 1010042，**不发货、不扣券、不按原价补差**。超限补发路径口径相同（:3200-3211）。
- 会导致券没了的场景：①同一张券并发下两张现金单（重启后客户端锁丢失，或者不同 giftID 的锁不互斥：锁按 giftID 记，但 CheckCanUseDiscount 是按券的计数比较，未核）；②券宿主活动 103745/103746 结束时 ItemRecycle 回收券，而付款晚到；③现金单在途时，用同一张券金砖直购了别的包。
- 影响：普通路径下钱已收、不发货，钉钉告警「paid order not fully delivered errCode=1010042」（:1076-1080），客户端仍收到 BuyGiftSuccessNtf（:1082-1089）。网页补款路径下金砖已加又被扣（净值只剩 Num−Dollar 的赠送部分）。平台重推被 DB 订单去重挡掉（DeliveryModule.cs:301-307），不会自动补发。团购计分窗口内见 D2：每 5 秒重试，无钉钉告警，窗口结束后才降级（CanHandle 每次拉取都会按窗口重新判定：ServerPlayer.UnionRechargeBargain.cs:11-21、ServerRechargeBargain.cs:52-62）。
- 白拿折扣（不扣券也拿到折后价）：正常路径和超限路径都已经堵住（:3027、:3200-3216）。RestoreLostDiscountFlag 在不持券时不补标记，按「欠付」处理并告警（:2302-2307 与 WarnIfDeliveryUnderpaid），这时玩家实付折后价、拿到全额内容、没扣券，属于已知的设计取舍，只告警。

## c. 现金守卫（1010010）/ 余额预检（1010019）是否误拦

- 结论：**无风险**。
- 折扣券没有 Prepare，现金单付款前不调用 CheckCanBuyGift，所以 `IsUnpaidCashPurchase`（:2271、:2293-2296）只拦公开环境非金砖的本地 BuyGiftReq（这本来就是正确行为），不会出现双倍券 #2 那种情况。
- 金砖余额预检只在 BuyGiftReq / 团购本地路径执行，取的是 `realPackPrice`（折后价，:2265-2286），用券时余额只需要够折后价。余额不足返回 1010019 的行为和普通礼包完全一样（客户端由同一个按钮发起，补款入口怎么走属于客户端逻辑，未核）。

## d. 返券 CouponRebate

- 刷券循环：每用 1 张券返 1 张，每个活动实例上限 10（ActvOnline 103745/103746），所以 1 张券每期最多当 11 次用，这是设计内的有界循环。先占次数再发（CouponRebate.cs:61-62）。只有发货成功才返（GiftMeta.cs:3124；超限路径 :3248-3251）。结论：**无风险**（设计内）。
- 上限≤0：`CouponRebate[0]<=0 || [1]<=0` 时这个实例不参与返券（CouponRebate.cs:98），不会出现「0 = 不限」的歧义。**无风险**。
- 跨期：计数键的参数是活动配置 ID，值里另存实例 ID，换实例就清零（:47-51）；值是 long（TaskDataHandler.cs:206），不溢出。**无风险**。103745 和 103746 如果同时在同一个玩家身上开着，只按「最早结束」的那个计数，它结束后另一个从 0 起算，实际上限变成 20：两行是否会同时开，**未核**（取决于 iGame 排期）。
- 重放 / 补单：普通单靠 DeliveryModule 的 DB 去重；团购单靠 receipt 去重（UnionRechargeBargain.Payment.cs:78-113，重放只推快照、不再调用 apply）。所以不会重复返券。**无风险**。
- 退款：**有风险（D5）**，不收回返的券。
- 返券失败：只记日志，不打断发货（:72-75）。

## e. 重放 / 补单 / 掉单补发 / 退款撤销

- 同一订单号重放：DeliveryModule 内存缓存加 DB DuplicateKey 去重（DeliveryModule.cs:158-161、301-307），不会重复扣券或重复发货。**无风险**。
- 团购可靠路径：用 receipt 加 payloadHash 校验，重放不再执行 apply。**无风险**。
- GM 补单：`GMCashGiftDeliverySimulate` 只编进 Debug 产物、gold 环境禁用，不带 extraInfo，不涉及券（PayMeta.cs:774-812）。线上人工补发走邮件，与券无关。**无风险**。
- 价格绑定：DeliveryModule 只打 Info 日志、不拒单（D4）。
- 退款：现金退款按 cfg.Content 回收，券不退、返的券不收（D5）。和双倍券「扣成负数难」不同，这里回收走 DebtRecycle 欠账，不是本次重点。

## f. iOS pending 价位 / 折后价位不存在

- 服务端不编 `#if UNITY_IPHONE` 分支（GiftUtils.cs:38-44 注释原文：「服务端不编这段，照常认券」），所以服务端在任何平台都认 117/118 用券单。iOS 现金本来就付不了这两档，服务端没有风险。金砖模式过度拦截见 D9。
- 折后价位不存在于 PackPrice：见 D8，目前配置齐全，但缺少导表校验。

## g. 其它同类坑

- D3：团购计分按原价（和双倍券 #6「积分口径」同类）。
- D4：ResolvePaidPriceId 信任客户端的 realPackPrice（11-17 引入，提交 8a0929ed70e），现金到账路径没有任何校验，影响面不只是折扣券。
- 客户端在发货失败时仍收到 BuyGiftSuccessNtf（D1），和双倍券 #5 一样会引发「显示买了、实际没到」的争议。
- 每次可靠重试是否会重复打 BI（TokenOrder / user_asset）：journal 只回滚 mData（ServerPlayer.FishingGame.cs:15-30、FishingMutationJournal.cs），BI 日志不在回滚范围内，**未核**是否会产生重复 BI。
