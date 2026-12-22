# Text文案分工与ed/eb承接清单

目标：两个MR不争抢同一批key，配置可先审，代码随其消费者承接。

配置MR !5229只带TXT_配置字段文案；并显式排除TXT_SlotMachine_Title_3791。保留目标分支原有UI key，不删除或改写。UI新key前缀尚待leader转达，在收到前不新增UI key。

以下29个旧候选UI key不在本MR；完整16语值可从0aec46ef:gdconfig/tsv/i18n/Text__Text.tsv读出，Text_GiftCoupon_*中文源还在该候选LocalLanguage__配置.tsv。ed/eb只按自己的真实消费者接入，不直接复制整张旧Text。

|key|承接边界|
|---|---|
|`TXT_SlotMachine_Title_3791`|ed代码/UI；是否使用以实际消费者为准|
|`Text_ActvExchange_MemorialCard_MaxLevel`|eb满级停售C#同时承接16语|
|`Text_ActvExchange_ReturningCommemorativeCards`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_AlreadyPending`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_BaseHeading`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_BonusHeading`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_BuyWithout`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_ChangedAfterConfirm`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_Choose`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_ConditionChanged`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_ConfirmPending`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_CouponHeading`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_Exclusions`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_Expiry`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_Held`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_Multiplier`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_PrepareNotice`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_Preparing`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_PreviewHeading`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_PreviewNotice`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_PreviewUnavailable`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_Retry`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_Title`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_TotalHeading`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_Unavailable`|ed代码/UI；是否使用以实际消费者为准|
|`Text_GiftCoupon_UseAndBuy`|ed代码/UI；是否使用以实际消费者为准|
|`Text_SlotMachine_AllDifferent`|ed代码/UI；是否使用以实际消费者为准|
|`Text_SlotMachine_ThreeSame`|ed代码/UI；是否使用以实际消费者为准|
|`Text_SlotMachine_TwoSame`|ed代码/UI；是否使用以实际消费者为准|

返场商品消费者实际使用五个自动键TXT_ActvExchange_Label_3791017～3791021，已在配置MR完整16语；通用Text_ActvExchange_ReturningCommemorativeCards不替代这五键。活动名、道具名、礼包名、兑换标签、返场获得提示均归配置MR。
