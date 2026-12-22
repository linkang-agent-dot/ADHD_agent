# 多倍券弹窗源码交接

接手者需要知道：这轮已接入真实购买链并交付专用弹窗绑定源码，仍须主会话完成最终完整编译、独立复核及原生实机界面验收；不代表正式规则已批准或生产已开放。

## 源码范围

- 新建 `client/Assets/Scripts/UI/Gift/UIGiftCouponSelect.cs`，ID `379100007`。
- 新建对应 `.meta`，GUID `ef6845e988ef45f69aac8f3bb631c208`。
- 修改 `client/Assets/Scripts/Entity/Player/Gift/GiftMeta.Coupon.cs`。
- 未改 GiftMeta.cs、Builder/prefab/Auto、正式白名单/数值、服务端收据或SDK取消授权；未启动Unity/桥/服务器，未写main，未commit。

## 节点与API合同

`Root/Return`为原生关闭按钮，`Root/Title`为标题。`Root/Pack/{Name,Price}`；`Root/Coupons/Viewport/Content/Template/{Icon,Name,Held,Multiplier,Selected,Unavailable,Select}`；`Root/Preview/Viewport/Content/Template/{Icon,Name,Base,Bonus,Total}`；`Root/{Expiry,Exclusions,State}`；`Root/Buttons/{NoCoupon,Confirm}/Text`；五标题 `Root/{CouponHeading,PreviewHeading,BaseHeading,BonusHeading,TotalHeading}`。文本用TFWText，图标TFWImage，交互走现役UIHelper。Content不依赖具体布局组件。CurrencyIcon由prefab默认隐藏，价格通过原生GetGiftFormattedPriceByPrice展示，金砖模式追加金砖名称。

`TrySelectGiftCoupon`在原ReqBuyGift实际包解析后拦截，只显式配置且本地持有且活动开放的多规则进入专用窗。数据用ProtoUtility.Clone冻结。`GetGiftCouponEndTime`读现役ActivityMeta；`RequestGiftCouponPrepare`仅发Prepare并回调结果；`AbandonGiftCouponPrepare`仅移除客户端自动继续回调；`ContinueGiftCouponPurchase`仅显式确认后跳过这一次选择返回原ReqBuyGift。生命周期原有四容器Clear仍兼容，无需改GiftMeta.cs。

背包数量标“持有”，不声称为扣除预约后的可用数量。Prepare仍由服务端权威验证。固定普通道具奖励递归汇总；不把随机池/数量区间/概率/非道具/循环当确定总计。使用现役ActivityUtils过期道具替换口径后计算白名单bonus；普通道具首充双倍与服务端一致。额外累计充值/联盟等权益不在“基础道具预览”内。

## 付款保护与复核修正

默认未选券；不用券继续原链；关闭不下单。Prepare显式忙态与重复点击保护，15秒无结果后不自动支付、不发送伪Cancel，不允许换规则或不用券直接继续；允许用户以同requestID显式重试。迟到/关闭/失效的Ack不支付。成功Ack必须有token、rule/item一致、原activityID属于规则且仍开放。

独立复核发现首充预览基线漏洞：初始首充次数0显示×2，另一端购买使count1，旧实现Confirm与Ack重新采count1而误放行旧预览。已先用原样BuildPreview/Prepare复现失败，再加预览fingerprint：包含pack字段/实际价格、首充次数、支付模式、规则参数、链/所属活动cfg、过期替换triples及相关道具回收活动running flags。BuildPreview记录；Refresh仅变化重建；Confirm发现变化先重绘+ConditionChanged提示并return，要求再次确认；Ack对比请求捕获的原预览fingerprint与当前预览、实时状态，避免新基线覆盖旧预览。

## 验证及其边界

- 原 `server/Tests.SlotMachine` 本轮44/44通过，0跳过，未修改测试或服务端。
- `tools/coupon_ui_source_tests/run.py`抽取实际源码15个原样方法体，隔离假UI/支付/玩家实体运行，33/33通过。含上述真实反例、请求中状态变化、拒绝后重试、回收flags变化、未变化不重克隆、关闭与超时、回包身份及奖励展开等。`stale_preview_before_fix.log`保留旧源码的反例失败；`summary.json`记录本轮源SHA。
- 主会话首版完整client编译exit0（7265源/343引用）；fingerprint修复后须重新全编，此项由主会话记录。
- 本轮无Unity原生控件/字体溢出/滚动/tooltip/真实网络或支付实机验收；隔离测试不替代这些证据。
- 文案23个key及fallback见同目录 `coupon_ui_text_keys.json`；主会话负责16语、prefab和账本，不由本子任务改表。

## 主会话下一步

以 `coupon_source_handoff.json` 和 source-test `summary.json` 最新SHA为准完成完整client复编、独立checker复核，更新GUI账本。保留生产关闭和未批正式数值口径。后续获准实机时从真实礼包购买入口验证多券选择、逐项数量/实际价格、忙态、关闭、超时同请求重试、长文本和滚动/道具tip，并单独取得付款与发奖证据。
