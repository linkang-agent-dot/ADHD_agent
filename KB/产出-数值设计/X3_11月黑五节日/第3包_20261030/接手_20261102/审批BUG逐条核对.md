# MR !4876 三条审查意见

受众最关心：哪条是真问题、哪条证据不成立、实际改了什么以及还没验什么。

## 1／2：每日先发奖后claimed、转动先发奖后lastRequestId

**判定：在当前QA普通入包/资源路径，审查所述崩溃导致部分落库的论证不成立，不机械前置成功标记。** 独立验收员追链，主会话复核处理器、Storage及玩家整文档序列化。源码旁已补同步/同文档约束注释，未改变发奖行为。

- 两个请求处理器为同步void，无await。`server/ServerCommon/GameServer.cs`的DispatchMsg/Tick完成后才让出。
- `StorageMeta.Endow.cs → StorageMeta.AddItemList`普通Item仅修改背包内存，资源由ResMeta改内存；QA道具19001/19002/19003/52001/52002/52003均UseType=0。
- OnAddItem现有同步注册者及其事件调度未发现独立Save或老虎机请求重入；事件调度逐handler捕获异常。
- `ServerPlayer.GetPersistentData`一次把Storage／Res／Activity各Meta归入同一BsonDocument；EntityModule快照后单次写同collection与_id。同步操作未让出前，后台只能持有先前快照，不会自动读取当前一半资产。
- 因而“先写成功标记再发奖”并不比现状正确，发奖失败时还会引入吞奖，不能按diff顺序独断改动。

边界：此结论不是“任何未来奖池都安全”。新随机宝箱尚无正式Item/UseType/奖励组；AUTOUSE外显可能递归进入其他Meta，必须在正式投放确定后核准确路径。同步业务异常的原子回滚也不能由这份崩溃反证代替。当前未做新基线运行故障注入，旧10-30重登/冷重启是历史证据。

## 3：GiftData.couponPurchases无限累积

**判定：真实风险，修复进行中。** 准备每加一条，取消/结算只改状态；记录含额外购买参数、全支付凭据和奖励明细，完整保留在玩家BSON，长期存在16MB上限及保存故障风险。

不能简单按天删除：幂等重试、取消后迟到paid、旧退款都依赖这些冻结数据；现役退款没有可直接沿用的有限退款期限。也不能把历史挪到另一个玩家内字典或终身满N单后永久关闭功能。

修复设计：

1. 玩家文档只保留有界热journal与未完成预约；终态先随资产完整存盘。
2. 用永久独立receipt保存冻结凭证与cancelled/settled/refunded不可变revision，确认归档成功才移出玩家文档。
3. Prepare重传按requestID、支付/取消按token冷查；冷查故障不当不存在。
4. 多倍券退款走持久可靠收件箱：冷查→真实回收→refunded与资产同盘→归档完成后才消费；普通退款维持原路径。避免把无限历史转移到PayData.refundOrders。
5. 归档故障且热journal达到技术容量时，新预约暂拒，已有真实付款/退款留可靠消息重试；恢复后继续，不能丢单。

已实现并提交`eae88ca69bf`，PUSH-VERIFY及远端/MR/local SHA一致。券收据9文件＋老虎机2处同步约束注释；独立技术验收16/16无阻断，最终双端编译0错误、44项测试通过。细节及故障模型见`coupon_receipt_fix/README.md`，9文件hash吻合。真实Mongo索引/BSON/DB故障、SDK支付退款及新基线MP4未验，不能把源码修复当成支付运行放行。MR保持WIP，原机器人评论尚未重新触发审查。
