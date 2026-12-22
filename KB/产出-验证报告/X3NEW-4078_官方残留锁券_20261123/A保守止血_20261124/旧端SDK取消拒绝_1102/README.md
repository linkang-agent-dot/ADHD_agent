> 当前已由15:35上游merge阶段覆盖；新head与CI以[合并上游_1535](../合并上游_1535/README.md)为准。以下保留11:02历史记录。

# X3NEW-4078 A：旧客户端 SDK 取消拒绝，离线已提交待 GPT

目标：旧官方客户端+新服并存时，SDK取消/缺PayToken也不得误放券，使唯一券仍留给可能晚到的已付款订单。用户11:02批准服务端入口收紧，不做B/强制DLC门禁/TTL。

- !6108 → master：9dd055b814d33999967a76c1cebd7412d788951d，父48e70bc0f32，原分支fix/4078-coupon-lock-master-1123。
- !6109 → dev：5862e4dd325c87ab09d70571191dc118969adb59，父93bb2290e58，原分支fix/4078-coupon-lock-dev-1123-r2。
- 两线追加补丁相同，无强推；远端=head、未发布日志为空；MR均opened/can_be_merged/mergeable/无冲突，单一WIP:、draft=false，首行禁止合并保留。新head CI均success：master77189/dev77191。

## 决策与实际改动

生产只改GiftMeta.CouponPack.cs取消入口：先限定proof==PrePayAbortedCancelProof，再执行现有资格/请求绑定和preparedAt起20秒校验。SDK结果proof（IAS_ERROR_PAYMENT_IS_CANCEL、missing_pay_token等）直接拒绝，即使token新建未复用、客户端没更DLC、准备超过100秒也不放券。沿用现有参数错误，不放宽结算，不加协议。

共享IsValidCancelProof/CanAcceptCancelProof保留历史helper语义，不能据其单独判断服务端接受；真正可到达取消修改分支的proof只剩prepay，所以20秒约束覆盖所有可释放请求。新建未交SDK时4075/选择窗关闭仍保留，复用/未知token继续拒绝。

其余A资格保护保持：token绑定本次requestID，客户端Fresh集合仅新建未交支付入口；服务端prePayCancelEligible历史缺省false，复用先持久false再Ack。本轮没有改变这些字段或客户端实现。

## 新验证

每线31/31回归、29/29上游守护（本轮均未改断言）、新增混版本8/8；Hotfix本轮编译0错/135告警，引用已匹配的A主程序集。客户端相对上轮csc0错源码完全未变，提交diff与源字节已核，未冒称重新编客户端。

GPT LegacyReviewCases.cs原字节保存：在冻结A初版输出上两线复现风险；修复后原样探针在“服务端接受旧SDK取消”的风险断言处预期非0退出且无OBSERVED。驱动严格验证特定失败后再跑正向8项，整体exit0才算绿，不把风险探针原始非0当成功测试。

8项真实编译官方base旧客户端GiftCoupon/WebPay，实际发请求，不走新端本地拦截：两种SDK proof各在age0/20000/99000都拒绝，B仍1010064/拿不到token，A通过原样晚到guard，边界结算重复仍只扣券发一次；prepay在20000接受、20001拒绝。

边界：Prepare业务资格/冻结快照、SDK、数据库与扣券发奖提交仍是替身，JSON不是Mongo重启，边界结算一次不是完整实服支付事务。实际Android/SDK/DB存盘重载/晚到发货仍待leader放行后的实机与QA。GPT正式6108_A.md/6109_A.md已读，阻断针对父head，本轮按建议1修；新head待GPT复审，未声称已获批准。

## 生效与残留

完整A从官方代码上线仍要服务端主程序集+Hotfix配套部署重启、客户端DLC（本MR无新增整包项）；主程序集新字段不能靠旧主程序上单换Hotfix实现。若A主程序集此前已另行部署，本轮11:02增量只有服务端Hotfix，可对该匹配版本更新Hotfix；本窗口没有任何部署记录。生效方式.md已按最新SDK入口保护更新。

新服对旧官方端的SDK结果取消与复用预约取消均由服务端兜住，不依靠强制DLC门禁。客户端DLC仍负责新版本地资格及选择窗退出行为。SDK取消/支付失败/缺PayToken、超20秒、旧/复用/未知、丢包/丢Ack可能继续锁券，属于A接受的残留，不宣称锁券全部消失。

## 接管入口

完整目录：D:/CodexWork/X3NEW-4078_20261123/official_lock_2043/conservative_A_1124/legacy_guard_1102
verify.py master/dev：两线31、混版本原样反例+8项正向、29及Hotfix；脚本/具体命令/exit/日志在各线results.json。
qa/CouponPrePayCancellation/README.md记可复用命令；新增legacy_probe.py、Legacy/两份case已随代码提交。原样case的SHA在original-probe-binding.json；old client固定MRbase，红基线red-master/red-dev。patch-equality、tested-sources-to-commit、push-verified及mr-readback-summary绑定本轮提交。

禁止合并/去WIP/Unity/部署/iGame。下一步leader派GPT复审；无阻断才另行放行共享Unity，补冷状态与旧端SDK/晚到场景连续实录并逐字节还原。历史127秒片/88秒片、A初版31+29日志都不能替代本轮实机结论。
