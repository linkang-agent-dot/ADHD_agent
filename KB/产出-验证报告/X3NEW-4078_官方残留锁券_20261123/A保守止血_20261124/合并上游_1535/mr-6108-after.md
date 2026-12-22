⚠ 未经 leader/用户确认禁止合并

目标 master；同源分支追加 merge 提交，合入目标 8886ab41fbfb0a991200c3e791c6a07e4612b56e。不 rebase、不强推，保持单一 WIP:；draft=false 按用户明确选择。

## 触发与 A 保守止血

官方4078修复后，Prepare成功再关闭付款选择窗可残留锁券；直接根据SDK结果返券又会误放已交SDK、可能已付款晚到的预约。用户批准A「宁可锁券，不可误放」：只有本Meta本次Prepare新建、请求绑定且尚未交支付入口的token能发付款前取消。冷启动、本地状态丢失、未知/历史/复用token均不取消。交SdkBuyProduct前撤销本地资格；服务端不信旧端SDK结果。

服务端持久bool prePayCancelEligible：历史缺字段=false，新建且token绑定创建请求才=true。复用先持久false后Ack。OnCancelGiftCouponReq只接受 client_aborted_before_pay（PrePayAbortedCancelProof），再检查持久资格、token请求绑定、preparedAt起20秒。IAS_ERROR_PAYMENT_IS_CANCEL、missing_pay_token等SDK结果proof，无论新旧客户端、是否新建、是否超20秒一律拒绝，沿用现有错误码，不增加协议/B握手。

## 与上游修复的关系／冲突逐文件取舍（11-24 15:35）

两线均2处冲突文件，逐个处理，无批量选边：

- UITokenPayWebSelect.cs：采用上游!6112恢复的GP原生/Web双选项及按角色记住上次选择，保留完整1120高度。保留本MR的mCancelBeforePay/mCanContinue、Hide/Destroy/替换窗口一次性取消、原页有效性guard、确认前校验与交SDK前清资格。删除仅Web年代已不用的IsAndroidGpBundle及其Editor模拟变量。此前!6102仅Web已被上游回退，127秒仅Web历史片不证明现版本。
- GiftMeta.CouponPack.cs：两处复用先采用上游refreshedAt更新preparedAt，再await本MR的SaveReusedGiftCouponPackAsync持久化prePayCancelEligible=false，之后Ack；刷新时间不会恢复取消资格。服务端单一proof过滤和20秒校验均保留。
- 自动合并的GiftCouponPackHotfixPolicy.cs同时保留A的token函数和上游预约/刷新函数。Yuanchao Yao的CheckCanPrepareGiftCoupon仍保留；akedia的4075页面退出、1010064专用错误码与0b6e718取消窗口均保留，Prepare资格与实际付款检查不放宽。生日等资格仍走上游检查位置。
- 保留d3580a395b5上游行为：活动结束加1小时后预约不计入预占；有冲突的晚到付费订单进入PaidUnsettled持久记录/人工处理，无自动发货/退款承诺；仍有可用券且无冲突则正常通过晚到guard。不是本MR独立增加的TTL或B协议。
- 最后增量merge保留上游PayMeta国际GP有金砖余额时Web门控豁免，未触碰券取消资格。dev另包含目标分支媒体技能文档更新，MR相对目标分支不带这些无关差异。

GiftCouponPackPrepareGuardStructureTest：此前仅把ReqBuyGift精确调用断言由3参数改为透传request.canContinue的4参数；本轮29项源码/断言未改。原作者Yuanchao Yao / akedia由leader转达，不使用@。

## 本轮离线验证

每线34/34（原31保留，Android显示断言随!6112更新；新增3项验证复用刷新不能恢复资格、宽限期后冲突转人工、无冲突晚到仍可通过）；原守护29/29＋上游新增预约策略11/11；混版本正向8/8。客户端csc全错误计数0、服务端Hotfix及引用主程序集构建0错。具体命令/版本/退出码见证据目录各线results.json；最终日志以末次目标tip增量merge后的重跑为准。

GPT原LegacyReviewCases.cs原字节保留。修复后应在「新服务端接受旧客户端SDK取消」的风险断言处非0退出且无OBSERVED；驱动严格识别该预期失败，再跑正向8项，整体exit0才通过。不是把原始风险探针非0说成测试绿。正向8项编译真实官方旧GiftCoupon/WebPay：两种SDK proof各age0/20000/99000拒绝、B仍1010064、A晚到guard通过；prepay在20000接受、20001拒绝。

dev新heroDispatch proto由目标分支单边带入，执行Makefile g目标等价.NET ProtogenCli，exit0且无额外tracked差异；配置/proto相对目标分支无本MR改动。dev csc显式纳入新UI/HeroDispatch目录，未用旧Unity工程清单漏编冒充通过。

范围：实际客户端方法、完整服务端Cancel/复用保存及晚到guard参与；Prepare业务资格/快照、SDK、DB、扣券发奖提交为明确替身。JSON恢复不等于Mongo冷启动，宿主边界一次结算不等于线上支付已验。最新代码未上Unity，遵守leader15:35禁用指令；历史88秒/127秒片不能代替新版本实机。

## 生效、已知残留与后续建议

完整A新增CSShared持久字段，需要匹配GameServer主程序集＋Hotfix配套部署重启；不能只往旧主程序集换Hotfix。客户端本MR在GameMainLogic热更范围，可发DLC，无本MR强制整包项；建议先配套服务端、后DLC。旧官方端SDK结果/复用token取消由新服拒绝，不依赖强制DLC门禁。本窗口未部署/热更。

SDK取消/支付失败/缺PayToken、超20秒、历史/复用/未知、丢包/丢Ack/崩溃仍可能锁券；活动结束加1小时后的上游释放/人工处理不能等同支付安全查单。后续如要消除残留，需支付订单权威查单或B持久阶段/握手后再定释放策略；本轮不实现B、不自行加TTL。

## 证据与下一步

D:/CodexWork/X3NEW-4078_20261123/official_lock_2043/merge_1535_1124/冲突取舍与验证边界.md
同目录master/、dev/为本轮全套结果；qa/CouponPrePayCancellation/README.md为复跑入口。合并父链/远端SHA/MR/CI回执同目录归档。

待leader派GPT复审新head；无阻断后另行放行共享Unity补冷状态/混版本场景。真实Android、SDK扣款/收银台/网页回调及实服晚到发货交QA。禁止合并、去WIP；未触碰共享Unity或iGame。

本轮最终CI回执：!6108 cdad94ef765 的77416 success；!6109 cde11ba3dd3 的77426 success，均与当前head完全匹配。两MR API均can_be_merged/mergeable/无冲突；此为技术可合，不代表leader/用户批准合并。
