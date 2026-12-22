审查上下文（c96e4d7400d；仅文档补证，不改协议）：上一轮note887636的Ack缺errCode为误报。此仓不是标准protoc直出：`client/Packages/com.tfw.protobuf@1.0.1/Protobuf/Editor/protobuf-net.Reflection/TokenExtensions.cs` 的 `Tokenize` 在Regex.Replace中匹配所有*Ack，自动注入 `int32 errCode = 1004`。`server/Tools/ProtogenCli/ProtogenCli.csproj`直接Link这份官方生成器；Program调用ProtogenCore.Generate。

已提交的 `client/Assets/Scripts/CSSharedHotfix/Common/Protos/gift.cs`：PrepareGiftCouponAck约5198行、GetGiftCouponRLevelAck约5559行均有 `public int errCode { get; set; }`，Encode/Decode tag8032（1004）。两端完整编译0错误。不能按报告把requestID/rLevel从1改2或手加errCode，否则破坏编号/生成器重复注入。完整链路已写进仓内 `docs/features/gift-coupon-3740/README.md`。请按此真实生成约定审查，勿把所有Ack统一省略的框架字段误判为缺字段。

---
玩家持券点击原礼包时，可选择进入双倍专区并定位到原档，或继续原价购买。专区出售19个独立同价新SKU，每个本期限购1、成功购买消耗1券；核心奖励已在新Reward翻倍，钻石/VIP保持原量，新包不增加累计充值进度。

实现包含：

- 19 Pack、57 Reward、券、6领券任务、2活动及1组、19映射与40行R默认档；43个key覆盖16语。
- 复用活动外壳与任务/购买控件，两个子页、3分类、箭头圆点切档、原SKU定位；HUD数量角标及酒馆/获取途径小券标识。布局按v2.3c，横幅沿当前已确认文案。
- Prepare预占、固定奖励快照、按活动ID+startTime的限购账本、持久收据及重复订单保护；退款回收固定内容，不返已用券、不恢复本期名额。邮件/联盟礼物从持久outbox重试。
- 复用真实BI R级，不从终身付费猜阈值；原SKU跳入和玩家切档优先。原19个SKU配置未改，未迁入旧老虎机或原包动态bonus代码。

验证：

- 本WT全量ExportTable exit0，9张业务bytes反解与25份配置/语言bytes对账通过；独立离线配置13/13项通过。
- 服务端GameServer.Hotfix完整依赖与最后补丁编译均0错误；独立券测试10/10通过。
- 客户端7598源/343引用，实际WT覆盖的C#9全量编译0错误；静态检查48/48及DK检查通过。
- 另单独提交了3处基座C#10属性模式的等价C#9兼容写法，2文件3行，无业务行为改变。

R默认SKU/价格/订单占比及配置/协议入口见仓内 `docs/features/gift-coupon-3740/README.md`。

保持Draft：尚未进行共享Unity实机、真实SDK/Web支付/退款及数据库故障补投联调；已向leader排eb之后，不另开Unity或替换主仓DLL。价值折钻/总投放敞口仍是上线前未核项。本MR未部署活动、未处理排期，不代表生产已开启。

横幅补充：AO 103741 的 ActvDesc 使用已确认文案「黑五专享！限时礼包双倍奖励！」，正式 key 为 TXT_ActvOnline_ActvDesc_103741，16 语齐全；客户端沿现役活动描述绑定读取。该增量已重新本地导表 exit0、客户端编译0错，并逐一解码16语包核实。

审查修复（2c05770fe7f）：支付资格使用订单消费键，本地活动/礼包资格结果、联盟邀请intent与消费位同玩家存档；显式调用现役消费者，避免事件总线吞异常。邀请独立持久待办，自动入盟先查权威成员索引恢复；有盟短期推荐弹窗最多提示一次，极端崩溃可能漏这次提示，核心资格和自动入盟待办不丢。邮件/联盟礼物使用冻结payload与接收端持久幂等，RPC移出支付gate并加有界等待，Prepare/Cancel忙超时明确回Ack。已查领券/退款/联盟礼物同类持久化边界。

修复后完整Hotfix与客户端C#9编译均0错误；专项21/21通过，包括现役StorageData/ReduceItemByID/ItemData变更、结算快照、资格执行后保存失败崩溃重载：最终只扣1券、发200奖励一次、两资格各1。其余为订单重放、事务回滚、归档恢复、联盟Ack丢失与消费者异常。真实Mongo进程故障与共享Unity实机仍未验；当前保持Draft，录屏方案已交leader排共享Editor。
