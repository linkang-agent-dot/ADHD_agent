# Editor支付入口直接本地发货不能当SDK在途夹具

- 日期：2026-11-24
- 现象：冷态前置点击确认后券已扣且Local token已结算，不能继续断言pending
- 根因：UNITY_EDITOR的PayMeta.SdkBuyProductImp直接发BuyGiftReq，是本地模拟付款，不是实际外部SDK在途
- 处理：该段只记录Editor正常模拟发货；另用新SKU和券、实际Tgs缺PayToken入口/旧SDK形状网络请求保留预约，再做真实域重载+Mongo重启复用；不声称真实SDK下单
- 状态：已修正
