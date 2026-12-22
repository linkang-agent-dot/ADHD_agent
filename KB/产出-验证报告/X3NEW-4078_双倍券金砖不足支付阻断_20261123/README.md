# X3NEW-4078：代码候选与离线验证已备，实机按用户决定排队

目标：双倍券礼包金砖不足时可进入现有现金直购／快捷网页支付；在不足弹窗关闭或前往买金砖时不提前占券，实际金砖购买仍严格校验余额。

## 当前状态

用户明确选择「主窗口继续使用，4078排队」。未占用共享Unity、未写主仓C#、未提交／推送／合入、未改Jira状态；GUI未complete。原海妖预览本地化候选仍单独保留，未被本案取消。

工作树 `C:/x3p-wt-4078-coupon-pay-6a7`，分支 `fix/4078-coupon-payment-6a7`，基线 `58a3eb22553517d32a323650d37de37eedd8c83d`。11个精确文件已暂存：5份生产C#，客户端回归4文件，服务端回归2文件。提交由用户操作。

## 修改、范围和原因

- 客户端 `GiftMeta.GiftCoupon.cs`：先判定支付路由。无quick且金砖不足时先开原不足弹窗；确认现金后才Prepare；quick则Prepare成功后带原凭证进入现役web支付。现金确认不再重进金砖购买入口。发送前重验实例、价格和可购买状态；保留去重、超时、Ack授权校验与原quick埋点。
- `GiftMeta.WebPay.cs`：只新增private无副作用条件检查；普通礼包原TryQuick方法逐字不动。
- `UIGoldBrickShortageDialog.cs`：新增仅双倍券填写的延迟确认回调；先捕获回调、CloseSelf后调用，避免关闭清Data。未填写时原普通礼包现金逻辑、关闭回调均保留；无布局或文案改动。
- 服务端 `GiftMeta.cs`：保留public三参API，以private四参核心区分准备凭证与实际付款；默认严格。`GiftMeta.CouponPack.cs`只有新建和幂等Prepare显式跳过末端付款／金砖余额校验。活动、SKU、限购、券、钻石、结算幂等规则保留，实际购买未放宽。
- 主仓已有未提交的非金砖PayFailed放行helper，本候选以明确的支付校验分离覆盖同一意图，未碰主仓原件，不靠吞错误实现。

## 已亲自复跑的验证

1. 完整客户端离线编译：7717份源、343引用，0错误（306条警告记录在日志）；候选3份客户端源叠加编译，DLL时间晚于源文件。日志 `client-build-final/client_compile.log`。
2. 客户端真实完整券逻辑、不足弹窗、完整WebPay方法，在C#9受控边界下45/45通过。主代理复跑 `client-review-final/`；同套旧HEAD编译成功、运行23通过／22失败，明确抓到旧版提前Prepare和quick重进normal入口。
3. 服务端实际生产支付尾部10/10通过，含不足／刚好／差1／现金／钻石／折价；两完整生产文件Roslyn语法通过。主代理复跑 `server-review/`，旧HEAD实际支付尾部Prepare返回1010019，红测成立。
4. `git diff --cached --check`通过；源与测试SHA一致；主仓5目标SHA与初次定位一致。完整11文件补丁已生成；针对当前主仓在途cash helper生成的5生产文件overlay仅做 `git apply --check`，通过且未应用。

边界：离线回归stub了外部Meta、SDK、WndMgr／Unity环境；不是Unity真实流程、完整服务器构建或支付到账回调证明。原生分支已执行，WebGL未验证。55个用例不能替代上述待验项。

复跑命令（输出目录需明确给出，不下载依赖）：

```powershell
python -X utf8 <WT>/qa/ClientCouponPayment/run.py --output <D:/新输出目录>
python -X utf8 <WT>/qa/ClientCouponPayment/run.py --source-ref 58a3eb22553 --output <D:/旧版红测目录>
python -X utf8 <WT>/qa/ServerCouponPrepare/verify_prepare_payment.py --output <D:/服务端输出目录> --baseline HEAD
```

旧客户端红测预期exit1；新客户端及服务端命令预期exit0。具体边界和测试实现见两份qa README。

## 唯一续做入口

本目录 `candidate-verification.json`绑定11份文件SHA和测试边界；`gui-evidence.json`已登记排查和编译，runtime仍空；`candidate.patch`是对HEAD的完整候选，含测试；`current-main-overlay.patch`是对记录中主仓现场的5生产文件差异，不能不核新SHA便应用。原静态定位保存在 `原始静态定位.md`。

等当前owner正式交接后：重新读取 `C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json`；比对主仓目标SHA与新的在途改动，先备份；受控暂挂候选、真实编译，使用授权测试号／支付stub逐场景验证金砖足够、quick、现金确认、关闭、补金砖、普通现金与无效券；保留连续交互证据，核原凭证透传和单次发货，不发起真实付费。恢复共享现场后GUI finish/complete，另报告整服构建、平台回调和集成状态。不得另开Unity或替换候选DLL冒充实机。

目前磁盘C约3.05/D3.58/E5.90GiB，未大构建、无删除；离线24MiB客户端DLL只留D，不复制进主仓或KB。
