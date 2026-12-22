# 3740 固定券包：服务端实施交接

接手人最关心：哪条代码实际负责扣券与限购、失败后能否恢复、哪些验证已完成。

## 实现与决策

- `GiftMeta.CouponPack.cs` 是唯一券事务入口。19个稳定新SKU为3740001–3740019；Prepare仅接受配置映射指定的真实giftID、新Pack及固定券3740000。Reward在Prepare冻结，结算通过原生`AddGiftReward`的专项旁路发快照一次，不做动态bonus。
- `GiftData.CouponPack.cs` 只新增DB内部字段。期次键由`GiftCouponPackReceiptPolicy.InstanceKey(activityID,startTime,packID)`产生；`GiftMeta.CouponPack.Activity.cs`在活动下发/登录/重连/热更补真实30型gift，原生GiftInfo同步已购数。未把30加入全局白名单。
- Prepare请求ID别名、token、真实订单指纹独立防重。未付预约不按超时自动释放；确定取消只释放预占。真实付款晚到仍校验券余额和原期名额，不能降成原包或无券发翻倍；合法准备的真实付款跨结束可以结算，活动结束或手动下线后不再返回新的支付准备凭证。
- 玩家事务复用现役`FishingMutationJournal`与通知批处理通用设施；不依赖老虎机。扣券、奖励、购买态、收据及待发邮件/联盟礼物在玩家实体内提交，再用`SaveEntityAsync(RETRY_UNTIL_SUCCESS)`可靠落盘。保存/校验失败抛出，`MessageMeta`保留可靠收件箱。
- `GiftCouponPackReceipts`是玩家无TTL永久收据集合；热日志先随资产存盘，再写永久收据，最后清热日志。待发布真实付费资格事件`payEventPending`未完成的订单禁止归档。
- `GiftMeta.CouponPack.Outbox.cs`延迟购买邮件、联盟礼物与PayOrder资格事件。邮件沿原生reqId幂等投递；联盟礼物用专用Req/Ack，联盟先保存真实礼物与热ledger，再写无TTL的`GiftCouponPackUnionReceipts`，清热ledger可靠保存后Ack。来源校验使用Server scope、CallerID、注册PLAY服务对应逻辑服、联盟成员及SKU GuildGift绑定。普通联盟礼物路径保留。
- `TriggerRechargePointCount`开头直接排除新SKU，覆盖901/904/903/900/902；`PayMeta.AddTotalPayMoney`保留真实收入与PayOrder资格事件，只跳过RechargePointUpdate。现金、金砖、Web分别按实际cfgID调用。酒馆积分不从卡片展示Points发放。
- `GiftMeta.CouponPack.Refund.cs`与`PayMeta.GiftCoupon.cs`接管可靠退款。按准备时冻结的新Reward回收一次，沿原生VIP/自动使用包装/欠账处理，不叠bonus，不恢复券与本期名额。核心数量快照不随Pack.Content改动；VIP包装内部效果仍沿现役退款方法读取对应道具配置。
- `GetGiftCouponRLevelReq`直查现役BIServerMgr，无登录随机等待；每玩家60秒冷却、并发防重，失败保留旧R，未付费返回0。

## 验证证据

- 工作区：`C:\x3p-wt-bf-coupon-3740-df-20261109`，分支`feature/bf-coupon-3740-df-20261109`。
- `source_manifest.json`：服务端块25文件及最终SHA256，可直接用于精确提交与复核。
- `build_verified.log`：完整`dotnet build server/GameServer.Hotfix/GameServer.Hotfix.csproj -v:q --nologo`，exit0，133警告/0错误。
- `build_accepted.log`：取消幂等最后单行修正后重编Hotfix（依赖程序集未改，BuildProjectReferences=false），exit0，133警告/0错误，33.23秒。
- `tests.log`：独立`Tests.GiftCouponPack`项目10通过/0失败；测真实mutation journal失败原位回滚、已退款仍不恢复名额、跨期键、取消后真实结算revision，以及归档前保存失败/归档失败/清理保存失败恢复。
- `source_checks.json`：9项专项源码守卫，覆盖0券Remove、取消时间不变、payEventPending不归档、稳定SKU门禁、充值入口早退、无动态bonus、来源Discovery映射。它是补充静态证据，不替代真实支付联调。

## 未验证与下一步

未起服、未开Unity、未执行真实SDK/Web支付或Mongo断连/重启故障注入。本轮编译与纯事务/归档测试不代表支付与实机验收通过。主代理按manifest亲核关键接点、分块提交，然后在获交接的测试环境验证现金/金砖/Web、重复回调、重启补投、结束后晚到与重复退款。只读GM为`GMGiftCouponPackStatus`，显示热订单、取消/结算/退款与各期giftID/已购状态；永久冷收据仍需DB只读查询对应集合。

因确定取消而名额/余额与晚到真实付款冲突时保留可靠待处理订单，不自动改发或吞单。玩家已离开原联盟或GuildGift配置后来改动导致联盟礼物校验失败时保留outbox，需按GM/订单证据人工处理。退款后券与名额不返还的业务口径已固定。

## 固定订单合同补充

券付款直接核对原始`ntf.giftCfgID`与准备凭证`packID`，不用链档解析覆盖原始SKU。DeliveryModule对带`couponExtraInfo`的所有订单启用持久投递，包括字段不匹配而需保留待处理的订单。现役ResolveDeliveryCfgID只在全买/子链档分支改写配置ID，giftID自身不会把原SKU解析成新SKU；此补丁是显式合同约束，不宣称复现了仅giftID不同即可绕过的漏洞。补丁仅两处服务端文件，专项源码守卫已通过，`build_payload_guard.log`为Hotfix fresh编译exit0，133警告/0错误，58.36秒。
