# 双倍券Prepare提前拦截正常补款入口：代码对照

核查时间：2026-11-23T09:52:29+08:00。绑定只读 `origin/master@8fd4bf64e8355ecccc90d430a3d40335f9ae4887`；无fetch/pull、源码/配置改动、Unity、构建、部署。它比昨日f08fb95多了预约错误/取消策略更新，但本报告涉及的Prepare余额守卫仍在。

## 判定

**代码已证实存在功能链路缺口，不能把双倍券“代币不足”简单判为正常余额不足。** 普通礼包在金砖余额不足时本应进入现金直购、网页补款或购买金砖入口；双倍券在此之前新增了服务端Prepare，复用最终购买余额校验，可能先回1010019，导致本来可用的补款入口无法到达。旧现金!6000/!6001仅豁免非金砖Prepare的1010010，没有覆盖mode2余额不足这一路。

但**两玩家当时命中该路径仍需现场证据**：PrepareAck实际1010019、服务端purchaseMode=2及public/checkinnercurrency开关、当时金砖余额/价格、运行版本。截图3张券只能证明持券，22/23无金砖变动不能单独证明当时余额0或充分。其他RUB现金购买成功只证明另一个实际现金订单链可用，不能反推本单已进入支付。

## 普通礼包链

1. `client/Assets/Scripts/UI/Gift/UIBtnPurchase.cs:664-667` 的DoBuy直接调用GiftMeta.ReqBuyGift，没有券Prepare前置。
2. `client/Assets/Scripts/Entity/Player/Gift/GiftMeta.cs:116-145`通用资格检查后，mode2现金档比较GOLD_BRICK和CPackPrice.Dollar（:210-222）。余额足才Send BuyGiftReq（:245-249）。
3. 余额不足时先TryQuickWebPayForShortage（:224-230），否则Show UIGoldBrickShortageDialog（:233-242）。因此不足是“转补款”，并非必须立即终止购买。
4. 快捷web的实际条件是webPayOpen、GP安卓世界包、GpWebPayQuickOpen=1、该价有WebPrice（`GiftMeta.WebPay.cs:52-68`）。不满足仍弹不足窗，不可泛称所有设备都会自动跳web。
5. `UIGoldBrickShortageDialog.cs:58-63,83-89`显示拥有/需要金砖，现金直购按钮ForceCashDisplay并调用BuyGiftInCashMode；BuyToken超链接可以进入金砖购买。主动放弃/去买金砖关闭才回1010019（:101-104），而不是将一切不足都视作购买失败。
6. `GiftMeta.WebPay.cs:20-49` 的BuyGiftInCashMode明确绕过IsGoldBrickMode：WebGL走对应WebPrice.WebKey/aggregate；原生可走支付方式选择（:153-183）或普通SDK现金。WebPrice按PackPrice.Dollar映射（:304-316），缺web档位/门控关闭时仍依赖现金SDK可达性。
7. DoPlatformPay（:74-118）在处理限购/待支付锁后调用PayMeta.SdkBuyProduct；`client/Entity/Player/PayMeta.cs:102-117`在Android/iOS/WebGL非Editor环境实际调用TgsHelper.BuyProduct。这里的SDK/PayProxy只是下单入口，收银台打开/SDK初始成功不是已扣款或发货。

## web_charge → inner_coin与现金发货

- 服务器真实付款通知进入 `server/GameServer.Hotfix/PlayerMeta/PayMeta.cs:370-406`。券订单先包入ExecuteGiftCouponPackPaymentAsync（:373-377），其中apply才进入真实发货分派。
- WebPrice.WebKey订单由ApplyDeliveryProduct→HandleWebGiftPaySuccess（:401-406）；`PayMeta.GoldBrick.cs:88-125`先AddRes(GOLD_BRICK,WebPrice.Num,WEB_CHARGE)，再NotifyDeliveryGiftByGoldBrick。
- `Gift/GiftMeta.cs:934-977`以PackPrice.Dollar扣金砖：DecInnerCurrency→TryUseRes，默认reason INNER_COIN（`PayMeta.cs:118-121`），再按同订单事件域发奖/TokenOrder。因此可表现为user_asset `web_charge`入金砖→`inner_coin`消耗，净额可能0但购买成功。**它是网页充值档位成功回调的服务端闭环，不是每个RUB现金订单都一定有这两条；普通现金IAP可以直接发礼包。**
- 当前master实际web档位已核：`gdconfig/tsv/Pack__WebPrice.tsv`中Price102/Dollar199对应WebKey `com.gamename.web.1.99`、Num210；Price111/Dollar1999对应WebKey `com.gamename.web.19.99`、Num2100。因此这两个已配置价位可从零金砖通过网页真实付款获得足额金砖后消耗199/1999，净余11/101；仍要求渠道/门控可达，不能由配置反推玩家实际用了web。
- 有风险边界必须保留：现役NotifyDeliveryGiftByGoldBrick在金砖不足时会报警仍继续，DecInnerCurrency可能静默失败（:961-969）。因此不能笼统宣称所有实付分支都有完备余额守卫。对本次修改需确认允许的web商品Num足以覆盖冻结Dollar，现有订单/价格身份校验不可放松，也不能用这个已付款异常兜底代替支付校验。

## 双倍券为何到不了补款

1. `UIActvGiftCouponShop.cs:213`将普通购买按钮ConfirmAction改为Buy(rule.ID)；`:384-397`最终调用ReqBuyGiftCoupon并将error message直接PopTips。它绕开普通DoBuy直接ReqBuyGift的起点。
2. `GiftMeta.GiftCoupon.cs:144-160`检查活动、当前礼包实例、券；`:164-190`发送PrepareGiftCouponReq。
3. 服务端 `GiftMeta.CouponPack.cs:58-66`在确定实例后先CheckCanPrepareGiftCoupon，失败立刻Ack返回，尚未创建/复用此次授权。
4. `GiftMeta.CouponPack.cs:115-127`调用CheckCanBuyGift，仅当错误1010010且非金砖时返回成功；1010019仍原样返回。
5. 一般SKU的服务端购买检查 `GiftMeta.cs:2240-2263`：priceId取extra.realPackPrice或cfg.Price，先防无款现金直发；mode2 && IS_PUBLIC_VERSION && ENABLE_CHECK_INNER_CURRENCY时比较GOLD_BRICK和Dollar，不足1010019。这里说的是固定券SKU普通cfg支路，不是arkGiftExtraInfo另一个支路。
6. 客户端 `GiftMeta.GiftCoupon.cs:223-237`在非0 Ack时本地化→completed→return；只有Ack成功且授权/窗口有效才ReqBuyGift。于是缺口发生在普通链条“余额不足→现金/充值选择”之前。

调用链对照：

```text
普通礼包 → ReqBuyGift → mode2+余额不足 → 快捷web 或 不足窗现金直购/购买金砖
         → SDK真实付款 → 服务端回调 → web_charge→inner_coin+发货 或 现金IAP发货

双倍礼包 → ReqBuyGiftCoupon → PrepareReq → CheckCanBuyGift
         → mode2+public+check+余额不足 → 1010019 Ack → PopTips → 结束
         × 尚未进入ReqBuyGift，所以没有普通补款入口
```

## 修复边界（仅建议，本轮未实现）

可考虑将**Prepare阶段**的余额校验与最终支付/发货资格分离，允许合法固定券SKU在“仅当前金砖不足且随后可进入现役现金/补款入口”的条件下获得授权，而不是无条件吞掉1010019或放开整个CheckCanBuyGift。预约只冻结券名额/奖励快照，不发奖、不扣券、不扣金砖；仍要检查活动实例、券可用/占用、限购、SKU/价格、选择一致和请求幂等。

后续安全不变：
- 本地金砖实际购买 `CouponPack.cs:184-195,226-238`仍要求mode2、有效授权，并在实际结算再次CheckCanBuyGift；不足不许发货/扣券。
- 真实付款通知 `:168-181`仍校验订单、固定SKU、price、web产品Dollar匹配及payload hash；不能使用裸BuyGiftReq伪造已付。
- 结算 `:203-238`保留永久token与gift/pack/rule/activity/coupon/price/extra一致、orderKey/hash防重、本期额度与本地期限、券可用检查；`:245-266`仍在通知批+mutation journal中扣1券→apply→奖励完成→已购/已结算落账。失败不得消耗券或发奖，重复订单不得多扣。
- 覆盖补款成功、普通现金成功、明确取消/窗口终止、网络/银行拒付、并发/重复、过期/迟到付款与未支付直发拒绝。不能为容许充值把最终余额/支付凭证守卫一起豁免。

## 两新玩家的证据界限

2020305/2240：原图3张券、治疗包199、绿240/划120可支持券专区UI与双倍展示已生效；当前master治疗券SKU3740001→Price102→Dollar199。它不证明已准备成功/发起付款。应核点购买时PrepareAck=1010019、mode2和金砖余额；随后RUB现金成功可用于证明普通补款路径有可比性，但仍需同渠道/客户端条件核对。

2489140/2590：多次Prepare、orders0说明支付前反复尝试的可能性高，但没有原图或Ack实际错误码时不能排除活动/券占用/限购等Prepare错误；不能直接认定同因。两个case目录本轮未修改，数据查询由各自执行者负责。
