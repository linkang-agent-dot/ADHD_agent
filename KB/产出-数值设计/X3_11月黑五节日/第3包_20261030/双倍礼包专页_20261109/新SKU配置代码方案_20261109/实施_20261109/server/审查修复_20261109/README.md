# !5316：券订单PayOrder消费与崩溃重放修复

接手人最关心：重复的是哪类副作用、哪一份收据能阻止它、保存失败后会不会丢核心资格。

## 当前结论和边界

2026-11-09，本轮基于`5fb0eed7c937d9818c1319d443cf01df8cfdef38`在专用WT实施。当前生产源码已冻结，精确13文件及SHA在`source_manifest.json`。未动index、未commit/push、未启服、未操作Unity。

**原问题不等于本单再次发货。** 现役券扣券/发奖已由settledOrderKey事务防重；旧PayOrder outbox广播的实际消费者是：ActivityMeta开启累充门槛个人活动、GiftTriggerConditionBase刷新充值门槛礼包、UnionMeta推荐/自动加入联盟。旧代码先Fire再保存pending=false，崩溃后会重复这些资格消费者。EventMgr还会catch订阅者异常后继续执行，不能据广播返回就认定所有资格都成功。

## 实现与为什么

- `GiftCouponPackPayOrderConsumer.Apply`显式顺序调用三个现役消费者。`ActivityMeta.ConsumeCouponPackPayQualification`薄入口调用原OnPayOrder；礼包通过获授权的`GiftTriggerConditionBase.RefreshCouponPackPayOrderQualification`（仅_SERVERLOGIC_编译）；联盟只冻结独立邀请intent。非券仍走原Event订阅路径。任何消费者异常向上抛给journal，不再被EventMgr吞掉。
- `GiftMeta.CouponPack.Outbox.ConsumeCouponPackPayOrderAsync`用真实FishingMutationJournal捕获玩家各Meta与礼包触发桶；活动/礼包资格结果、联盟邀请intent、`payEventConsumedOrderKey=settledOrderKey`和pending=false在**同一个玩家快照**提交。结果与消费key已耐久但旧pending重投时，Apply直接去重，不重跑消费者。
- 同步消费者中断时journal回滚；保存失败时内存保留成对结果/消费key，下一次先重试保存而不重消费。进程崩溃则加载旧快照，结果与key一起不存在，至少一次重试，不会只丢完成位。通知在成功保存后发布；若保存后、发布前崩溃，资格数据仍可从登录快照恢复，不靠再次执行消费者恢复。
- 联盟邀请在`GiftCouponPackPurchase`保留独立pending/started及原先联盟ID。无盟自动入盟的重试先读PlayerIndexUnion，再调用原生在线注册权威确认，已入盟则恢复玩家状态，不再Join；索引/RPC不确定及非终态返回保留待办。首次入会中断时不能沿旧TryRepair的unionJoined前置门槛跳过查询，专项入口显式支持这一状态。
- **已确认的唯一业务取舍：有盟推荐弹窗最多一次。** started先持久化；若在started保存后、提示发送前崩溃，最多漏一次短期推荐弹窗。核心活动/礼包付费资格与无盟自动加入待办不丢。没有采用“先清核心pending再Fire”的方案。无候选通知邮件使用冻结uniqueId，重复重试沿原生reqId去重。
- 邮件和联盟礼物RPC全部移出扣券/发货gate。发送邮件JSON/联盟目标参数的冻结快照；Ack后重新取得gate核同待办身份，匹配后才清除并保存，过期回执不覆盖变化后的待办。超时不等于远端取消，仍以原reqId/orderKey重试。
- 联盟礼物提取现役`GiftCouponPackUnionGiftConsumer`，真实礼物+热收据先同联盟实体保存，之后写永久冷收据，再清热收据并保存才Ack。Ack丢失/冷收据重投不会再创建礼物。接收端来源/成员/SKU GuildGift校验保留。
- 本案gate获取上限10s，券/联盟保存调用上限15s（AT_LEAST_ONCE），失败保留可靠收件箱/待办并由timer重试。Prepare/Cancel获取失败明确发ErrCodeAsyncCallTimeout Ack并return，只有成功获取才进入Release finally。外部联盟RPC现役默认10s，TGS原生HTTP默认30s，券邮件调用方15s返回重试。

## 15秒调用方超时为何不会旧写覆盖新写

这不是取消Mongo写，也不是乐观版本号。依据当前`server/ServerCommon/Modules/Entity/EntityModule.Persistent.cs`：

1. `SaveEntityImplAsync`（539行）按entityID获取`mExplicitSaveGates`（548行），底层try/finally直到`SaveEntitySerializedAsync`真正返回才在567行释放；调用方WaitAsync超时不释放这个底层锁。后续显式Save等待10秒或返回BUSY，不能并发启动第二写。
2. `SaveEntitySerializedAsync`先在619行等待旧mSavingTasks结束，再在636行取GetPersistentData快照；取快照到667行登记新mSavingTasks之间无await。668行await实际DB Task，671行再次等待存盘状态完成。
3. `BatchAddSaveTask`在436行发现该实体显式锁被持有时跳过，正常定时存盘也不会取另一份旧快照并发写。

因此普通显式/定时路径按“旧写完成→新快照→新写”串行。这里没有改EntityModule。异常FastSaveAll兜底/进程外直接改Mongo不属于该正常写入保证；本轮未运行这些路径。

## 同类链路只读追踪

- 领券：AO103740为普通任务活动。`ActivityMeta.Msg.ReceiveActivityReward`先置finishSubItems.received，再同步Storage.EndowReward，标记和券库存都在同一玩家Data；本案券是普通堆叠道具，无独立远端发奖outbox。此轮没有修改普通领奖引擎，也没有把PayOrder修复解释成领券重复问题。
- 退款：`GiftMeta.CouponPack.Refund`在同journal中执行冻结清单回收/欠账与refunded标记，随后确认保存才返回可靠消费；重放仅保存/归档，不再扣一次。不返券、不恢复名额。`DebtRecycleMeta.AddDebts`对本地库存/欠账同步修改，无独立异步扣回RPC。原生RefundMailMgr日结通知队列仍是原机制，本轮未改成新邮件系统。
- 联盟礼物：接收端热/冷收据保证与真实gift提交顺序不变，并用实际生产consumer补了丢Ack和归档失败重载测试；改有界保存失败不会提前回成功Ack。

## 验证证据

- cwd=`C:\x3p-wt-bf-coupon-3740-df-20261109`。
- `build_accepted.log`：`dotnet build server/GameServer.Hotfix/GameServer.Hotfix.csproj -v:q --nologo`，**完整依赖构建exit0、133警告、0错误，48.79秒**。包含Prepare/Cancel超时Ack最终补丁。
- `tests_accepted.log`：`dotnet test server/Tests.GiftCouponPack/Tests.GiftCouponPack.csproj -v:q --nologo`，**exit0、21通过、0失败，72ms**。原10项+下列新增11项。
- `source_checks.json`：11项源码守卫全部通过；`source_manifest.json`列本轮13文件最终SHA。git diff --check通过。
- 客户端全量编译由主代理另存证据；子代理未借用Unity编译代替服务端编译。

### 新增测试与生产入口对应

所有新增测试位于`server/Tests.GiftCouponPack/GiftCouponPackCrashReplayTest.cs`，显式序列化持久字段/可写协议属性后重新创建对象，非只在同一个对象上改布尔。

|测试名|崩溃点/断言|调用的现役生产入口|
|---|---|---|
|DurableResultsWithStaleOutboxPendingCannotConsumeTwiceAfterReload|结果与消费key已保存、旧pending重放；资格各一次|GiftCouponPackPayOrderConsumer.Apply|
|CrashInsideConsumerRollsBackResultsAndReceiptThenReloadCanRetry|消费者已改部分结果、完成key前抛错；真实journal原位回滚|Apply + FishingMutationJournal|
|FailedDurableSaveAndProcessRestartReloadsOldSnapshotWithoutDoubleGrant|消费后保存失败，重载旧快照再消费；结果和key成对耐久|Apply + journal + 快照重载|
|SameProcessSaveFailureRetriesSaveWithoutRerunningConsumers|保存失败但进程未退出；保留内存消费key，只重存|Apply|
|ExplicitQualificationDispatcherPropagatesFailureWithoutCompletingOrderOrInvite|三个真实生产dispatcher回调中第2个抛错；第1结果回滚、第3不执行、重载能重试|Apply三消费者入口 + journal|
|NativeInventorySettlementThenPayOrderCrashReloadKeepsOneCouponCostAndOneReward|现役StorageData从券1/奖励0，journal内ReduceItemByID扣券、ItemData.AddNum发200并UpdateData；保存结算快照后资格消费崩溃重载；券0/奖200/资格各1|StorageData/ItemData原生库存原语 + journal + Apply，未复制结算判断|
|AutoJoinResponseLostRestoresAuthoritativeMembershipBeforeRetry|外部入盟已接受但完成保存前断；从权威会员结果恢复，不第二次Join|ConsumeUnionInviteAsync|
|CrashAfterAdmissionBeforeAutoJoinStillRunsOnReload|started保存后、外部加入前断；无盟待办仍重试|ConsumeUnionInviteAsync|
|ExistingUnionRecommendationIsAtMostOnceAcrossCrash|提示发送后完成位前断；重载不重复短期弹窗|ConsumeUnionInviteAsync|
|UnionGiftAckLostReplaysPermanentReceiptWithoutAnotherGift|联盟完整保存、Ack丢失且对象重载；冷收据恢复不再建礼物|GiftCouponPackUnionGiftConsumer.ConsumeAsync，真实UnionGiftItemData|
|UnionGiftCrashAfterGiftSaveBeforeArchiveRecoversHotReceipt|gift和热收据已存、冷归档失败；重载只归档不再发gift|GiftCouponPackUnionGiftConsumer.ConsumeAsync|

**范围必须区分**：这些是实际生产consumer、真实mutation journal和现役DataModel库存原语的持久快照重载单测，网络/存储边界由测试替身控制。没有启动真实Mongo进程注入断电/断网，也没有执行真实SDK/Web付费、联盟跨进程重启或Unity实机。因此不宣称真实Mongo/支付故障联调已通过。

## 主对话下一步

按manifest亲核并提交13文件，push后让AI针对本轮diff复审。真实支付/进程故障与UI录屏继续按已有实机方案验收；后续不得只凭本单测把运行时联调标完成。源码已冻结，未经本轮新反例不继续扩查。
