# 多倍券收据有界化交接（2026-11-02）

受众关心：MR4876 的玩家文档增长风险如何消除、旧退款和迟到付款如何保住、验证到了哪一步。

## 结论与实施状态

已在 `C:\x3p-wt-bf-week3-mech-20261030` 实现有界热日志＋独立永久收据，未 commit/push。改动文件及 SHA256 见 `source_manifest.json`。源码策略故障注入测试和服务端编译已通过；尚未连接真实 MongoDB/Unity 实机，因此这份交接不代表支付退款已做运行验收。生产正式投放范围仍未定，保持关闭；QA rule1244 / Item2810005 / 2x 未修改。

## 根因、先例与决策

原 `GiftData.couponPurchases` 每次新 Prepare 加一条，取消/结算后不删除。`purchaseExtra`、白名单、实发 bonusItems 与整份 paidOrderProof 都在玩家文档里。字典同时承担 Prepare 幂等、取消后迟到 paid 授权、结算幂等、旧退款快照，直接按天数或终身条数删除会破坏业务。

已实读的现役先例：`server/GameServer/Model/Order.cs` 与 `DeliveryModule.OnNotifyDeliveryReq` 按 OrderId 独立存支付 body；`OapTokenOrder` 与 `PayMeta.HandleOapTokenOrderAsync` 明确区分独立集合索引和玩家文档内资产/结算水位。券订单采用后者的原子性支点，不引入 Mongo 跨文档事务，也不修改 DB/Entity 公共框架。

固定顺序：资产＋热收据在玩家文档内提交 → 独立收据插入成功/查回同内容 → 删除热收据并存盘。归档失败保留热日志；清理存盘失败则重启时重做同一不可变收据插入，不能重复发货。

## 存储与状态

`CommonDBModule` 集合 `GiftCouponReceipts` 不设置 TTL。各终态为不可变版本：1=取消、2=结算、3=已退款。`_id=<playerID>:<token>:<revision>`，token 冷查按 3→2→1 走主键。新版本不覆盖旧取消态，取消后的迟到真实 paid 可恢复热日志、只发原礼包、不扣已释放的券；Local 取消单仍拒绝结算。

请求别名为版本0，`_id=<playerID>:request:<requestID>`。不同 requestID 复用同一 pending token 时仍永久记下别名；否则 B 请求复用 A 后，B 重试会失去幂等依据。请求索引唯一 `(playerID,requestID,revision desc)`；Prepare 查热记录或该索引，版本0再按 token 查当前状态。DB 查询错误始终抛出，不解释成 NotFound。

技术预算：同时未支付预约最多64条、玩家热日志最多128条、冻结 extra 最大4096字节、冻结白名单最多128种。未支付预约不按时间清理；真实取消释放预约。新增 Prepare 在预算内可以继续尝试，即使某条历史终态归档失败。真实 paid/退款无每日或终身订单限额；热日志已满且归档仍失败时，将订单留可靠收件箱重试，恢复后继续。旧存档若已超预算，不强删未支付预约。

停止写冗余 paidOrderProof 全 body，保留旧字段兼容旧 BSON；选项校验仍用冻结 purchaseExtra，支付 token/orderKey 的原授权判定不放宽。

## 退款旁路与边界

仅带 couponExtraInfo 的 RefundProductNtf 进入既有 `IPersistentReliableMessageHandler`。冷收据加载与校验成功后，原回收动作和 `purchase.refunded=true` 同玩家文档原子保存；保存失败保留可靠消息。新券退款不再追加普通 `PayData.refundOrders`，避免把无界历史搬到另一玩家字典；旧 refundOrders 命中仍兼容为已退款。

新 Prepare 与券退款都要求基础 Content 可确定性展开、奖励全为普通道具。随机/非普通道具/配置失效的券退款在回收前抛错，不写 refunded、不消费收件箱，交恢复配置或人工排查。普通退款原有日志/人工告警行为保留；多倍奖励白名单的 GEM/VIP/GOLD_BRICK/券自身/AUTOUSE 排除保持。

退款日结邮件沿用现役契约：RefundMailMgr.AddPending 只做玩家 ID 的 HashSet.Add，无外部 IO；放在 BI 调用前，避免 BI 异常跳过邮件登记。它本来是内存队列，重启会丢当批通知名单；本次不扩成邮件持久化系统，也不在 duplicate 跨日反复登记。

## 验证与复跑

`tests.log` / `coupon_receipt.trx`：Tests.SlotMachine 全套44条通过，其中16条属于本次券策略/源码契约。真实链接生产 `GiftCouponReceiptPolicy.cs`，注入初次玩家保存失败、归档失败、归档已写但 ACK 丢失、归档后清理保存失败、部分归档失败，并以重建内存方式检验重启恢复；1万单累计后热表只保留未支付项、冷收据可查。版本优先级覆盖取消后迟到 paid 和退款。源码契约覆盖 request/token/alias 冷查、DB错误非NotFound、可靠退款旁路、退款位、无TTL、停止写全body、固定可回收内容守卫、邮件登记先于BI。

`compile.log`：`dotnet build server/GameServer.Hotfix/GameServer.Hotfix.csproj -t:Compile --no-restore -v:q /clp:ErrorsOnly`，最终0错误（包含既有告警）。本次有界策略测试链接进入 `server/Tests.SlotMachine/Tests.SlotMachine.csproj`，未增包。

复跑：

```powershell
dotnet test server/Tests.SlotMachine/Tests.SlotMachine.csproj --no-restore -v:minimal
dotnet build server/GameServer.Hotfix/GameServer.Hotfix.csproj -t:Compile --no-restore -v:q /clp:ErrorsOnly
git diff --check
```

## 未决项与主对话下一步

1. 独立复核新增9个文件/改动，重点看保存→归档→删除、request别名、退款可靠分支；按机器 manifest 的 hash 检查后续是否又有修改。
2. 主对话跑完整双端编译。新增 shared 字段仅在服务端内部 couponPurchases 下持久化，仍需 Unity 侧编译确认。
3. 上线前在真实测试服验证 Mongo 主键/唯一索引和 BSON round-trip、旧取消单迟到 paid、归档后老订单重放/退款、DB超时/恢复、进程在各保存点崩溃后的恢复。当前自动测试没有跑真实 Mongo 或整套支付 SDK。
4. 归档的持久性采用现役 CommonDBModule.InsertAsync/FindOneAsync 和其部署连接配置。集群 write concern/journal 的具体部署值未实测；若要求跨独立 Mongo 故障域 failover 也不丢已确认收据，必须另核部署持久性契约，不能把进程崩溃测试冒充集群回滚测试。
5. 正式规则配置尚未确定；保持生产关闭。不要把本轮源码修复与真实支付退款运行验收合并宣称完成。
