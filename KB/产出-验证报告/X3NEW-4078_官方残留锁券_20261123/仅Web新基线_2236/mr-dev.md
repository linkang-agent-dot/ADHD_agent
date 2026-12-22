源分支改用fix/4078-coupon-lock-dev-1123-r2：原分支已推d449后上游更新，按要求rebase；仓库pre-push禁止一切改写历史（含force-with-lease），故保留旧分支、不绕hook，用同一已验HEAD新分支正常推送。

本MR目标 **dev**。当前候选 c212fbc81f943a86be0a94c7331ba965e33b70c7，发布前已rebase目标tip ff0ab533d84c4e745ef252220349304de86b3f6a。最后一次rebase只带入无关UIHeartRoad.prefab上游修复，受测生产源码8份SHA逐一完全相同，证明见post-rebase-source-equality.json；本轮全部编译输入C#未变。

## 触发与修改

官方4078修复后，金砖不足且不走quick时，确认现金取得Prepare授权；之后关闭支付方式浮窗未取消预约，另一券包被1010064挡住。本次只修客户端未付款退出的预约清理，复用现役协议，不新增服务端TTL。

- 选择窗关闭／返回、隐藏、销毁、复用仅通知一次；用原token发付款前取消。原专区Ack后退出也透传生命周期，IUpdate与确认前再次检查。
- 保留公开ReqBuyGift／BuyGiftInCashMode／PendingPayLocks.Lock原签名，私有／新增重载承载透传。明确SDK取消／缺PayToken沿用TgsHelper现有proof并清本地在途锁；未知SDK失败可能已扣款，继续保留。精确couponToken防止第二次选择窗误取消已交SDK的同一笔订单；Web无档位／下单前售罄也清理未交SDK的券预约。
- 包含上游!6104：Android GP仅Web、原生行隐藏、内容由1120减180为940。沿现有iOS模拟先例加UNITY_EDITOR限定Android-GP验收flag；播放器构建不含该flag。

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
