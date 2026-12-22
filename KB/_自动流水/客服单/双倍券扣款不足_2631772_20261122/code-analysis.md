# 双倍礼包“代币不足”：只读代码判据

目标：为玩家2631772/生产2700报错对齐代码分支。核查2026-11-22T19:17:54+08:00；只读远端对象origin/master@f08fb95f26f7e9543082f89c18cfbe3850cb7818，没有fetch/pull/源码、配置、分支写入或运行操作。下列是当前代码可验证条件，玩家当时版本与真实数据由订单/日志调查另核；原图经数据执行者目视确认顶部蓝色双倍券×5，异国美酒按钮为金砖图标+1999，toast为Insufficient tokens；原图未显示金砖余额。5指券，不是5金砖；仍不据此判断金砖余额是否足够。

## 核心条件

- **“代币不足”游戏码1010019**：`client/Assets/Scripts/CSShared/Common/ErrCode/ErrCode.Gift.cs:106-108`，名ErrCodeInnerCurrencyNotEnough。余额权威是ResMeta[GOLD_BRICK]，不是双倍券道具3740000。`server/GameServer.Hotfix/PlayerMeta/PayMeta.cs:30-35`、`:106-121`；金额Dollar=USD*100，也就是金砖个数。
- **异国美酒1999档映射**：`gdconfig/tsv/ActvGiftCouponPack__ActvGiftCouponPack.tsv`中3740014→OriginalPackID11600、Family9、CouponItemID3740000；`Pack__Pack.tsv`两包Price均111；`Pack__PackPrice.tsv`的111→Dollar1999/GP产品com.gamename.gplay.19.99/iOS产品com.gamename.ios.19.99。它可显示$19.99或1999金砖，数字1999本身不能定支付模式。3740015/16为同族59.99/99.99档。
- **Prepare可先失败**：客户端`GiftMeta.GiftCoupon.cs:164-232`先Prepare，成功后才ReqBuyGift。服务端`GiftMeta.CouponPack.cs:65,108-120`将一般CheckCanBuyGift错误返回；只豁免非金砖的1010010旧现金守卫。`server/.../Gift/GiftMeta.cs:2240-2263`在purchaseMode=2、IS_PUBLIC_VERSION且ENABLE_CHECK_INNER_CURRENCY时比当前GOLD_BRICK和CPackPrice.Dollar。若该角色mode2且金砖<1999，此券SKU在Prepare即可1010019，尚未进入SDK或客户端金砖不足窗内的现金备用入口。**这能解释‘券够但代币不足’的条件路径；未核实际mode/余额/错误码，不等于本玩家已确诊。**
- **客户端不足与关闭回调**：`client/.../Gift/GiftMeta.cs:210-243`在mode2比较同一GOLD_BRICK/Dollar，不足转快捷web或UIGoldBrickShortageDialog；后者关闭/去买金砖但未点击现金直购时，`:101-104`回调1010019，message为空。`UIActvGiftCouponShop.cs:384-397`回调有错就PopTips(message)。如错误来自服务器Prepare，message由`GiftMeta.GiftCoupon.cs:223-226`进行本地化，UI表现不同，需要截图/协议区分。现金按钮`UIGoldBrickShortageDialog.cs:83-89`明确走BuyGiftInCashMode绕过mode2。

## 银行拒付、预约与支付模式

1. **银行拒付不会直接自动切到金砖。** 已找到mode变化来源：
   - 启动商店标签可达性：server/PayMeta.cs:218-248；CashStore不可达可从1改2，GoldStore不可达可2改1，未设按可达性选。日志`InitPurchaseMode: old -> new`。不是银行拒付触发。
   - 主动ChangePurchaseModeReq：server/PayMeta.cs:650-672，日志`ChangeShopMode: playerId=... mode=...`；1现金/2金砖。
   - **成功**web支付每日首次自动切：server/PayMeta.GoldBrick.cs:134-157，调用点:79/:127；日志`TryAutoSwitchToGoldStoreOnWebPay: switched to GoldBrick, playerId=...`。失败/银行拒付不执行成功路径。
2. **普通拒付不会自动取消券预约。** TgsHelper.Pay.cs:680-695仅在SDK明确IAS_ERROR_PAYMENT_IS_CANCEL时调用CancelGiftCoupon；缺payToken在:562-566取消。服务端GiftMeta.CouponPack.cs:135仅接受proof `IAS_ERROR_PAYMENT_IS_CANCEL`或`missing_pay_token`，普通网络失败/超时/关窗不取消，取消会记cancelProof/cancelledAt并持久化。不是“任意失败就释放”。
3. **一次拒付不等于卡死5券。** GiftMeta.CouponPack.cs:68-83会对同礼包/实例/选择的pending复用，且没有超时自动释放；不同有效pending各占1券。券总数<=全部未取消未结算reserved时才拒绝新预占，默认返回ParamError，非1010019；MAX_PENDING64/MAX_HOT128同样是参数类失败。5张券＋仅1个pending通常仍有4张可用。必须读取实际pending数量/实例/持券数才判断。预约只占券，没有在此冻结GOLD_BRICK。
4. 券持有<1在客户端GiftMeta.GiftCoupon.cs:144-160返回ResNotEnough；活动/实例不对ParamError。活动结束或取消的本地结算在服务端:211-223抛具体异常。不能仅凭“token”一词与1010019混同。

## 平台TOKEN与余额单位

OAP h5store代币接口复用同一ResMeta[GOLD_BRICK]：PayMeta.OapTokenOrder.cs:18-27直接返回原始金砖数；不是另一套钱包。平台order amount也是原始金砖数，不/100（:41-52）。余额不足平台业务码20（PlayConst.cs:68），日志`HandleOapTokenOrder balance not enough: orderId=... amount=... balance=...`。其20与游戏1010019是不同接口码。RealInnerCurrency=InnerCurrency/100美元展示不能拿来与1999金砖成本直接比。

SDK一般失败在TgsHelper.Pay.cs:680-711打印`BuyProduct result: code: ... msg: ... data: ... extension: ... subCode: ... provider: ... group: ...`并弹UIPayFailed；游戏回调通常1010010。聚合SDK成功仅表示收银台已打开仍可能映射PayFailed，不能当已扣款。

## 数据侧最短对证

- 先取得截图/实际错误码和报错阶段：PrepareAck / BuyGiftAck / SDK收银台 / 关闭金砖不足窗 / OAP业务码20。
- 按玩家自述Friday11-20与约2天前界定事件窗，不拿工单提交时间当发生时间；“5 tokens”已由原图确认是双倍券，金砖余额另查当时流水。
- 同时核giftCfgID3740014或原11600、priceID111、extra.realPackPrice、服务端purchaseMode、原始GOLD_BRICK余额及当时增减；当前余额不足以推历史。
- 搜索模式日志三类、SDK result、GiftCouponPack settled player=2631772/order/pack、Prepare/BuyGift错误；若OAP再用orderId/amount/balance日志。
- 若怀疑拒付卡预约，核couponPackPurchases的cancelled/settledOrderKey/couponItemID/packID/activityID/activityStartTime，以及永久Common.GiftCouponPackReceipts；保留原记录，不为测试强删取消。
- **已核金砖BI查询键：`Item_1700`**。`gdconfig/tsv/Item__Item.tsv`中ID1700名称“金砖”、分类“代币货币”；生成字段注释`client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/GoldPrice.cs:195`及`WebPrice.cs:228`均明确“代币（1700）数量”。`server/GameServer.Hotfix/PlayerMeta/ResMeta.cs:235/:279`将资源resID交给BIUserAsset.AddItem/UseItem；`client/Assets/Scripts/CSSharedHotfix/Game/Server~/BI/BIUserAsset.cs:56/:82`写 `asset_id=$"Item_{itemID}"`，增加为正count、消耗为负count、余额分别countAfterAdd/countAfterRemove。因此查询金砖资产流水用`asset_id='Item_1700'`，不要查`Res_1700`；券是`Item_3740000`。原始ResID.GOLD_BRICK生成声明的文件本轮未定位，不以不存在的源码行冒充证据；1700由配置与生成字段注释互证，BI键格式由实际写码确认。
- `BIUserAsset.cs:490-502`的`bi_usd`只是不含金砖的现金IAP中转：入账和等额消耗各1条后余额归0，不是玩家金砖钱包，不应用其余额判断能否付1999。

## 边界

旧!6000/!6001修复非金砖Prepare的1010010现金守卫，不能直接解释本次1010019。代码调查未查玩家后台/订单/资产，未测Unity，不提出修复或判玩家余额不足。
