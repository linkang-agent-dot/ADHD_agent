> 历史127秒仅Web验收；当前A保守止血见 C:\ADHD_agent\KB\产出-验证报告\X3NEW-4078_官方残留锁券_20261123\A保守止血_20261124\README.md。旧片未覆盖本轮冷状态修复，不作为当前通过证据。

> 当前状态（2026-11-24 00:20）：GPT 审查发现冷启动误取消在途券 token 的 P1，!6108 / !6109 禁止合并。此前编译、23+29 项测试和实录未覆盖该场景，不能作为 P1 修复证据。只读修法已提交，等待 leader 批准服务端持久阶段与下单门禁；未改代码、未再借共享 Unity。两个 MR 首行已加禁止合并提示，依旧单一 WIP: / draft=false。GP 仅 Web 依赖更正为 !6102。
> 修法入口：C:\ADHD_agent\KB\产出-验证报告\X3NEW-4078_官方残留锁券_20261123\P1复核_20261124_0020\P1修法_待leader审批.md

# X3NEW-4078 当前交付

两个单一WIP:标题MR已提交，API均can_be_merged／无冲突；未合并。平台draft=false按用户明确选择保留。

- [6108 → master](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6108)：27c56828bdc6d267eb2296167f1925dc871ef2fd，源分支fix/4078-coupon-lock-master-1123
- [6109 → dev](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6109)：c212fbc81f943a86be0a94c7331ba965e33b70c7，源分支fix/4078-coupon-lock-dev-1123-r2

当前验收入口：C:\ADHD_agent\KB\产出-验证报告\X3NEW-4078_官方残留锁券_20261123\仅Web新基线_2236\README.md

两线23项回归＋29项上游守护全绿、客户端／Hotfix零错；仅Web实机四类＋销毁／原页退出已验证，127.43秒连续实录。31文件／8610偏好／原MVID／4PID全部还原并交回leader。

未核：真实Android、SDK／收银台／晚到平台回调、完整分支客户端；外部收银台已建单关闭的业务范围待澄清，当前不据关闭直接返券。保持WIP，下一步leader派GPT并交QA；本会话不继续占用共享Unity。

旧!6088保持关闭。旧双选项88秒、live_1859、live_2024等为历史，不能证明新仅Web基线。dev旧远端d449保留，因仓库禁改历史改用r2。

# X3NEW-4078 当前仅Web基线

## 触发与修改

官方4078修复后，金砖不足且不走quick时，确认现金取得Prepare授权；之后关闭支付方式浮窗未取消预约，另一券包被1010064挡住。本次只修客户端未付款退出的预约清理，复用现役协议，不新增服务端TTL。

- 选择窗关闭／返回、隐藏、销毁、复用仅通知一次；用原token发付款前取消。原专区Ack后退出也透传生命周期，IUpdate与确认前再次检查。
- 保留公开ReqBuyGift／BuyGiftInCashMode／PendingPayLocks.Lock原签名，私有／新增重载承载透传。明确SDK取消／缺PayToken沿用TgsHelper现有proof并清本地在途锁；未知SDK失败可能已扣款，继续保留。精确couponToken防止第二次选择窗误取消已交SDK的同一笔订单；Web无档位／下单前售罄也清理未交SDK的券预约。
- 包含上游!6102：Android GP仅Web、原生行隐藏、内容由1120减180为940。沿现有iOS模拟先例加UNITY_EDITOR限定Android-GP验收flag；播放器构建不含该flag。

## 与上游修复的关系

保留Yuanchao Yao的CheckCanPrepareGiftCoupon：Prepare可豁免非金砖未付现金守卫和金砖不足，实际购买／结算仍严格。保留0b6e718的20秒取消窗口、akedia的4075专用错误1010064／Ack时原页退出释放／终态与晚到结算幂等路径；未改生日资格位置或增加重复helper。

GiftCouponPackPrepareGuardStructureTest只改1条顺序断言的精确调用串：ReqBuyGift由3参数改为带request.canContinue的4参数，原因是原页面生命周期必须继续透传。其余资格／付款／proof断言不变。两线各29项本轮全绿；原作者知情由leader转达，不使用@。

## 新基线与验证

本轮模块实机对应master候选e4a77ce131e0f53ee38411cce52f6a728b56fe2e（底a8a6d135214，原修复f31abeac664）及dev候选2c8509563f26de4ff4d1adc7cc4b25603628d842（底010ee9c2208，原修复0aadc6aa0a6）。旧双选项88秒片不用于证明这两个新基线。

- 两线完整客户端csc、服务端Hotfix均0错误；各23项真实源码行为／接线回归全绿，同组原基线均10过13失败。新增Android-GP真实OnLoad分支断言；Unity外部承载、Prepare创建和SDK是测试替身，详见qa/CouponPrePayCancellation/README.md，不把宿主测试当作平台验收。
- 新QA32894／本地3080，未购SKU、跳引导。Editor受控启Android-GP flag／多渠道／quick=0，执行真实OnLoad：多次实测nativeVisible=false、contentHeight=940。真实按钮→现金确认→Prepare→遮罩关闭→服务端释放，3740002真实Prepare成功，无1010064。额外实际隐藏后销毁／原页退出IUpdate释放均过。
- 实际TgsHelper缺PayToken错误入口返回1010009、原token释放，SDK信息提供者finally还原，另一SKU可再Prepare；这是受控真实错误分支，**不是Android SDK取消回调验收**。
- 4075现金确认后同一帧退出原页，Ack释放且不启动支付；正常金砖购买3740001：1000→801、券1→0、次数0→1。最终内存热预约0；Mongo16文档=7取消终态＋1结算＋8请求别名，仅3740001 purchased。
- 共享Unity是官方模块受控叠加，不是完整分支checkout。dev三份同模块生产文件逐字节一致，GiftMeta.cs保留dev生日／累充差异但两个变更ReqBuyGift方法指纹相同；dev另有完整离线验证，未声称启动完整dev客户端。
- 新片127.43秒、2982原生帧／实际23.42fps，输出2000×1740 H.264/30fps，全量解码exit0并已看关键状态；桥执行最长停顿1.780秒，真实连续采集，非截图拼片。31文件、git状态、8610偏好、原客户端MVID及4原PID逐项还原；实际forceReload回原DLL后核helper=false，再交回leader。

## 未核与边界

真实Android包入口、SDK取消／扣款回调、网页收银台与晚到平台结算、完整两分支客户端仍交QA。Editor中选择窗价格仍是现役格式（例如199），真实现金金额显示一并交QA。

**未下单的仅Web选择浮窗关闭／返回会取消；外部收银台已建单后关闭不等于未扣款，本MR不会据关闭直接返券。** 22:36派单对此措辞的业务范围已向leader／用户请求澄清，未增加危险的已建单关闭即取消语义，保留未知订单待权威结果。

付款前取消仍是20000ms接受、20001ms拒绝，超窗／崩溃可能残留；本次按授权不扩proof、不实现TTL。后续建议：服务端区分未交平台与已建单状态，结合订单权威查询回收；保留终态和token幂等，晚到成功明确结算或退款，不能盲目年龄释放后又发货，需独立评审。

## 证据与状态

证据入口：C:\ADHD_agent\KB\产出-验证报告\X3NEW-4078_官方残留锁券_20261123\仅Web新基线_2236\README.md
连续录屏：C:\ADHD_agent\KB\产出-验证报告\X3NEW-4078_官方残留锁券_20261123\仅Web新基线_2236\4078_仅Web_连续实机.mp4
还原回执：C:\ADHD_agent\KB\产出-验证报告\X3NEW-4078_官方残留锁券_20261123\仅Web新基线_2236\还原回执.json
原帧：D:\KB_录屏过程稿\X3NEW4078_01a207bb_20261123_225640
完整离线／逐步Mongo／源SHA／实际布局测量：D:\CodexWork\X3NEW-4078_20261123\official_lock_2043\master_a8_2236

仅按用户选择保留单一WIP:标题，接受本GitLab的draft/work_in_progress=false；待leader/GPT与QA，不合并。旧!6088保持关闭。

## 接管决策与替换条件

骨：原token、合法proof、20秒边界、实际付款严格、未知平台结果不释放、终态幂等。换QA/SKU/SID/资源量/Editor能力与原帧目录时重做基线、原入口和还原。强制Reload必须按现役GM签名携原md5＋force=1并核实际类型，不能只看成功回执；原主仓源码有未提交helper而原DLL无，继续保留该原有差异。

FINAL：本目录127秒仅Web实录、还原回执、收据审计、视频审计、GUI ledger及源码等价证明；完整原帧/日志在D盘。历史：上级目录88秒双选项及live_1859旧6088证据冻结，不能证明当前基线。当前MR：!6108 → master、!6109 → dev，均WIP标题／可合并但未合并。
