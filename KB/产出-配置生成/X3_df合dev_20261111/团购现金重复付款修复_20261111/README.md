# 团购重复实付款：补发本体修复唯一入口

MR：https://git.tap4fun.com/x3/x3-project/-/merge_requests/5446 → dev，opened / mergeable / has_conflicts=false。提交dbbb8517ece6d8dfa7a3445c642b42373e60e1fa，已用ls-remote与本地SHA核对。尚未合入或部署。本次7文件，全部在server/；工作区干净。WT=D:/X3Merge_df2dev_20261111/wt，分支fix/bf-groupbuy-duplicate-cash-dev-20261111。

## 用户决定与行为

用户明确要修BUG再单独提MR，不是禁用团购；随后确认「采用补发礼包本体方案」。每笔有效Cash/WebGift付款发对应礼包Content，同一订单重放不重复发，团购资格/增益/排名计分只结算一次。普通累充及真实付费统计仍记真实交易。不做自动现金退款，不兑换金砖，不改活动开关或数值。

根因：收据按source+orderID防重已存在，但新的第二orderID在已购期被PaidAuthorization的purchasedTierId>0挡住。修复以同一期、同档、同gift/token及首单已提交收据为前置，继续完整校验授权；第二笔走本体补发旁路，用原journal与独立收据持久化。补发不跑原生购买副作用、不覆盖首单settledOrderKey和purchaseVersion，成功后同步当前礼包状态。金砖/本地未付款仍限购；缺失首单收据或伪造凭证不允许补发。

生产修改：ActivityMeta.UnionRechargeBargain.Payment.cs（补发作用域与收据判定）；ActivityMeta.ServerRechargeBargain.cs（同授权约束）；GiftMeta.cs（受控旁路入口）；GiftMeta.RechargeBargain.Payment.cs（本体奖励、普通累充和收据邮件）。测试工程2文件+AllTests登记。无公共持久化字段、主程序接口、协议、客户端或TSV修改；代码仅GameServer.Hotfix。

## 验证

- 修前12项：4FAIL（两类团购×Cash/Web的第二实付订单），8PASS。
- 修后28/28：生产源码提取执行结算、授权、本体补发；覆盖同单回放、并发不同单、支付数量、非法token/gift、缺失/未提交首单收据、发奖失败回滚、保存异常后重试、首单资格与团购积分不重复。
- GameServer.Hotfix完整编译exit0、0错误、3209现有告警。命令见证据日志。只有测试文件在此后扩充，生产源文件未再修改。
- 附加旧回归43项：25PASS/18既有FAIL。17项钓鱼替身缺RefundProductNtf及券包成员，1项限购测试断言仍期待旧字符串；相应测试及输入源码未改，失败限购片段与父提交逐字节一致。未为刷绿改旧测试。
- 新测试的平台/持久化边界是替身，不代表真实扣款或数据库断电验收。未执行真实平台双设备支付、退款回收、生产部署或热更。普通退款链路本次未改；仍需沙盒确认后开放活动。
- 现役历史验收报告文字修订被GUI门禁误判阻止，未修改任何界面/布局，当前行为以此MR和本入口为准。

## 发布与接管

本单仅服务端Hotfix，可按现役受控热更流程发布；本轮没有部署。主合并!5439已于20:31合入dev（e5e23b78d107），不是本次修复单。活动是否开放仍需用户确认；先前暂缓上线的运营保护不因提交修复MR自动解除。

下一步：审查!5446→合入dev→按发布流程出Hotfix并在受控环境验证两笔不同实付款/同单重放/退款回收，再确认开放。不要回到自动退款方案，也不要把「可改BUG」理解成禁用活动。

证据：baseline_4fail_8pass.log、groupbuy_fix_tests.log、groupbuy_fix_build.log、groupbuy_existing_regressions.log、groupbuy_fix_verification.json、mr5446_final.json；源文件SHA256在verification中。D盘原日志=D:/X3Merge_df2dev_20261111/audit/。