> 11-24 17:37状态：leader已批准4078实机补测方案内容，尚未放行执行。等待明确「4078 放行（仅本轮有效）」后，再采集转盘还原后的实际基线并登记owner；≤90分钟，65分钟停新测还原。19:12不自动开工。方案：同案A保守止血_20261124/实机补测方案_1729/共享实机补测方案_待leader批复.md。未占用、未碰主仓/Unity/桥/服务。

# X3NEW-4078：最新上游已合入，两MR待新head复审

leader15:35授权的同分支merge与离线复验已提交推送；未rebase、未强推、未合MR、未去WIP、未触碰共享Unity。

| MR | 当前head | 已合入目标 | API | CI |
|---|---|---|---|---|
| [!6108 → master](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6108) | cdad94ef7653e785fc57cccd40d6247bcb62b0c1 | 8886ab41fbfb0a991200c3e791c6a07e4612b56e | can_be_merged / mergeable / 无冲突 | 77416 success，SHA匹配 |
| [!6109 → dev](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6109) | cde11ba3dd3d1c6af2dac1b5cfb70286397828a1 | 561d8887fe65d8629bae17eac9c5939ff6791b02 | can_be_merged / mergeable / 无冲突 | 77426 success，SHA匹配 |

两个源分支保留原名（dev用r2），均两次正常merge：首轮解2个冲突，提交9580d78a13c / 4cb083b8602；末次fetch又前进后，再无冲突合入WebPay门控增量，得到表内head。远端SHA=head、未推日志空、WT干净；完整父链、源码/fixture与提交一致性见本目录JSON。

## 核心取舍

- UI选择窗：保留上游!6112恢复的GP原生/Web双选项、上次选择和1120高度；保留A的关窗/销毁/复用一次性取消、原页有效性及确认前guard，交SDK前撤销本地取消资格。
- 服务端Prepare两个复用分支：先按上游刷新preparedAt，再用A helper持久化prePayCancelEligible=false，最后Ack。刷新时间不会恢复取消资格。取消入口仍只接受PrePayAbortedCancelProof并经过资格/token/20秒；SDK结果proof、新旧客户端、fresh/reused都不能越过该门。
- 保留上游d3580a395b5：活动结束+1小时后预约不计入预占；若晚到已付订单遇其他SKU占券，记录PaidUnsettled转人工，不承诺自动发货/退款；无冲突、有券仍允许通过。此为目标分支原有行为，本案不自行加TTL或B。
- 最新PayMeta国际GP有金砖余额时Web门控豁免照留。配置/proto相对目标分支无差异。dev canonical .NET ProtogenCli exit0、无额外tracked产物，提交hook视频/协议校验正常通过，未跳hook。

逐文件原因：[冲突取舍与验证边界](冲突取舍与验证边界.md)；两MR描述已逐条写入，首行禁合并保留，单一WIP:，draft=false按用户选择。GuardStructureTest此前仅ReqBuyGift断言透传canContinue，本轮29项未改；原作者Yuanchao Yao / akedia由leader转达。

## 本轮最终验证

每线34/34回归（保留原31，GP显示断言随上游更新，新增3项宽限/刷新组合）；原守护29/29＋上游新增11/11；真实官方旧端源码混版本8/8；csc全错误计数0、服务端Hotfix及引用主程序集构建0错（告警master191/dev192）。末次目标增量后已全部重跑，日志/命令/退出码在各线results.json。

GPT原LegacyReviewCases逐字节保留：旧风险断言「服务端接受旧端SDK取消」在修复后特定失败、原始非0且无OBSERVED；驱动严格核验，再跑正向8项，整体exit0。不可把这个原始非0描述为普通绿测。候选源码/冻结fixture与最终提交一致。

边界：实际客户端代码、服务端取消/复用/晚到guard参与；网络、SDK、DB和最终扣券/发货为明确替身。JSON恢复不是Mongo冷启动，边界一次结算不是实际付费事务。历史88秒/127秒片不证明最新GP双选项/A代码。本轮GUI ledger只记排查和离线编译，runtime仍pending，不执行GUI complete冒充实机。

## 接管与未决

唯一工作目录：D:/CodexWork/X3NEW-4078_20261123/official_lock_2043/merge_1535_1124。冲突三方原文、原始风险探针、编译/回归日志、MR描述/回读和push证明均保留；本KB复制关键报告和两线日志。复跑入口为分支qa/CouponPrePayCancellation/README.md；verify.py是本轮命令清单。

尚待：leader派GPT复审两新head；无阻断后另行授权共享Unity。两线新head CI均success（master77416/dev77426）；早期dev曾仅列旧流水线，现已等待到新SHA匹配回执。project pipelines列表403，未扩权或手工触发CI。保持禁止合并，真实SDK/收银台/冷启动/完整晚到发货仍待实机与QA。

完整A生效仍需服务端主程序集+Hotfix配套部署重启、客户端DLC。仅接受SDK前fresh关窗取消；SDK失败、超20秒、冷状态/复用/未知、丢包等仍可锁券，用户接受的A残留保留。B/权威查单/主动TTL未实现，禁止iGame或发布操作。
