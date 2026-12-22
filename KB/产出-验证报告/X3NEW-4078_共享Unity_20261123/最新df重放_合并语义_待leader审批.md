# X3NEW-4078 最新 df 重放方案（待 leader 审批）

状态：仅完成只读核对和方案；依据新收到的 leader 20:04 更正，等待批准后才新建分支、改代码或推送。原 !6088 的同分支合并方案不再作为交付路线；旧实录不证明当前 df。最终交付必须包含新基线的共享 Unity 实机验收。

## 合并后语义（提请审批）

从执行时最新 `origin/dev_festival` 开新分支，完整保留三处上游修复，再重放“先选择付款路由、后准备券凭证”的意图。建议保留上游 `CheckCanPrepareGiftCoupon` 名称作为单行适配入口，将其原来的“调用购买校验后吞掉非金砖 PayFailed”改为调用唯一共用资格核心 `checkPayment:false`；公开三参 `CheckCanBuyGift` 始终调用同一核心 `checkPayment:true`。两个 Prepare 位置继续调用该适配入口，实际购买和结算继续使用严格公开 API；活动、SKU、价格匹配、实例、限购、等级、生日资格等在共用核心内保持，不能因拆分漏检。不足且无 quick 时，关闭不足窗或前往买金砖发生在 Prepare 之前，因此不产生新预占；确认现金／选择 quick 后才 Prepare。若已发 Prepare、成功 Ack 到达时券商店已关闭，保留上游原 token＋`client_aborted_before_pay` 取消请求，并由服务端按准备后 20 秒窗口判定；SDK／网页下单后的关窗、网络超时不能冒充付款前取消。券真实为零仍报原资源不足；有券但全部被其他待确认订单占用时报 `1010064`，客户端必须保留 MessageMgrEx 的专用本地化映射并显示提示，不重试付款、不当成余额不足、不强行释放订单。

## 三处上游变更及接线

|提交|已核实的变化|新分支保留方式|
|---|---|---|
|`71df60c4cdbd562b8d1ce6523e85047d4a4968eb`|新建和幂等 Prepare 改调 helper；只豁免非金砖现金的 PayFailed，实际付款守卫保持|保留两个 helper 调用点；helper 改为资格核心的薄适配，移除吞错实现。只有一套业务资格判断和一套付款尾部，不并列保留两种豁免策略。|
|`0b6e718251bdf60342fc598d35505bc44affc64c`|`PrePayAbortMaxAgeMs=20_000`；pre-pay 中止凭据只在 preparedAt>0、now>=preparedAt、差值<=20秒时有效；取消后迟到结算保留告警及原冲突检查|完整保留策略、Cancel handler 和结算保护。20秒只限制这种中止凭据，不等于所有预约20秒自动释放；SDK明确取消／missing_pay_token继续走原策略。|
|`137bf9f97322c54d42a8095148719fc8be29fe24`|无券与全预占分开；新增1010064、热更安全常量和词条；成功Ack后canContinue=false发送付款前中止取消|从最新df继承 policy及meta、客户端Ack中止分支、MessageMgrEx映射、词条和现有测试。不得只带5个旧候选文件覆盖最新文件。|

读取时远端 df 为 `eab2293e690f1b8e867d3d0953bedbd6768446b1`；已用 `merge-base --is-ancestor` 核实它包含上述三提交。批准后开工仍需重新 fetch／核对最新目标，而不是将该 SHA 视为永久固定基线。

### 客户端是否需要识别 1010064

需要识别，但当前 df 已具备完整显示链：`OnPrepareGiftCouponAck` 对非零 errCode 原样调用 `completed(error, MessageMgrEx.GetErrorCodeLocalization(error))`；`MessageMgrEx` 将 `GiftCouponPackHotfixPolicy.CouponReservedErrorValue` 映射到 `Text_ErrCodeGiftCouponReserved`；券商店 `UIActvGiftCouponShop.Buy` 回调执行 `UIHelper.PopTips(message)`。因此推荐保留并验证现役链路，不再新增重复错误码分支，也不在 AOT ErrCode 上新加静态字段。新测试须检查该码阻断所有实际付款入口，并在新基线实机看到对应文案。

### 必须保留的取消边界

- “关窗不占券”仅指本次不足弹窗在确认现金之前关闭；已有历史订单预占不会因此清空。
- Prepare 已发出而尚未下单：只有匹配的真实成功 Ack、有效 token、原调用方已结束，才走上游付款前中止取消；服务端20秒窗口仍有最终决定权。
- 当前 df 的客户端 Prepare 等待为15秒，超时移除请求；未知／迟到 Ack 会被忽略。它不保证服务端预约释放，也不能据本地超时宣布“无锁”。本案不擅加预约自动过期；实测若留下预约，须记录其 token、时间和状态，交 leader 裁定。
- 已下单但支付回调未到时保留预占；收到1010064不能用“关窗”“超时”作假取消凭据。保留本地实际金砖扣款、已取消订单迟到付款、重复订单的原严格校验。

## 批准后的执行与验收

1. 从执行时最新 df 新建稀疏 WT／新分支；基于最新文件逐块重放意图，不 cherry-pick 旧 merge，不将旧文件快照整份覆盖。QA保留在 `qa/`；同步目标线现有守护测试，使其验证薄适配＋共用核心，而不是旧吞错实现。
2. 重跑客户端45项、服务端10项及 `--baseline <新分支基线>`，按新基线补充1010064／真实policy、20秒边界和“付款前中止”断言。定向运行上游真实守护测试；客户端整程序集 csc（含真实Analyzer）和完整服务端Hotfix离线构建均需零错误。此前 b394 的离线绿只归属于该旧候选，不能直接移作新分支的验收证据。
3. 向leader排队，取得新的共享Unity交接后再操作。保存新鲜现场基线，叠新候选／重编／Reload，重新跑原6个用例并连续录屏；原片仅作历史参考。补验：真实Prepare在Ack前关闭券商店后收到成功Ack→取消凭据／服务端取消结果；20秒内外策略；有券但被**不同SKU**待确认订单占满→1010064真实提示且不付款；无券仍资源不足。同SKU幂等Prepare可能复用原token，不能拿来伪造“全预占”用例。
4. 不伪造Ack或平台回调；已下单不因关窗释放。真实Android quick、SDK扣款和网页回调若仍不可测，继续明确交QA。源码版本、服务端预约／收据、画面和时间点关联；所有原始录屏落D。最后逐字节还原共享现场并交回leader。
5. 按最新指令关闭旧 !6088、开新 WIP MR→dev_festival；新标题只用一个 `WIP:` 前缀，不推 dev/master。新MR描述绑定新分支／新实录，不能把旧实录写成最新df已通过。

## MR标题兼容事实（待执行时解决）

本机此前已实测：当前GitLab19.5.3下，仅写 `WIP:` 的 !6088 曾回读 `work_in_progress=false`；其当前 `Draft: WIP:` 标题才回读true。最新指令要求新标题只保留 `WIP:`，必须遵守；创建时需核实是否支持独立设置草稿状态，若平台无法同时满足则据实报leader，不能自行再加第二前缀或仅凭标题宣称草稿。此阶段不修改旧MR元数据。

## 当前现场与证据

- 更正到达前已存在的旧分支：`fix/4078-coupon-payment-6a7`，`b39479945ec5d01f6a980260688377832074dae6`，WT `C:/x3p-wt-4078-coupon-pay-6a7`；本阶段确认WT干净，未继续改代码／提交／推送。
- 旧MR：[!6088](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6088) 仍保留原状；待leader批准后执行关闭及新建MR。
- 三提交完整diff、定向diff和目标源码快照：`D:/CodexWork/X3NEW-4078_20261123/leader_correction_2004/`。
- 旧实录和还原回执保持冻结；它们证明旧现场测试与还原，不能证明当前df的新语义已实机生效。

下一步：leader审批本文“合并后语义”；获批后才执行第1步，再排共享Unity。当前不声明开发／验收完成。
