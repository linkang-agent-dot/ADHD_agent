# X3 df → dev 合并唯一接管入口

当前 MR：https://git.tap4fun.com/x3/x3-project/-/merge_requests/5439
旧 !5436 / !5437 均已关闭，禁止再用于合并。新单 opened / mergeable / has_conflicts=false / squash=false；尚未合入 dev，当前账号无 dev 合并权限，需 Maintainer 点合（不要 squash）。

远端分支 merge/df-dev-release-20261111，提交 289efbdc796dc1a5e2d342a53ed0f029fc245264，已用 ls-remote 对齐本地完整 SHA。WT=D:/X3Merge_df2dev_20261111/wt。证据=D:/X3Merge_df2dev_20261111/audit/ 与本目录 证据/。

## 必须保留的决策

- df 提交 769a0ab4c5b 删除了35个热更/停服部署工具文件；只凭提交写“迁上游”不能认定可接受。用户2026-11-11指出删除风险，本次合并保留 dev 两套完整实现、所有门禁/测试/文档及Claude薄入口；不改造或放宽原运维行为。
- 35文件 Git blob 与 dev ba9997ac34f 全部一致，新MR相对dev整文件删除0。相对旧MR仅改这35文件、CLAUDE/docs目录计数和dev正式TABLE_DATA_VERSION；没有额外业务/TSV变更。
- 合并历史保留：d50fcf29eeb(dev+df)，4fcd3f13ec6补dev背景券热修，961bdc1263f合入dev ba9997ac34f并保留运维工具。真实双父，不 squash，不反向合dev→df。

## 验证及未决项

运维离线10组测试9过1失败。通过：hotfix test_gate、deploy test_gate，以及hotfix cprev/effect_replay/kadmin_refresh/readout/release_trace/svc/wss_curl。失败：dev原有test_build_freeze F14，断言jolt断连应拦冻结，但同版build_gate已无_jolt检查；文件逐字节等同dev，因此是原有测试/实现不一致。本次没有改工具和测试去刷绿，未执行生产热更/部署。不把离线结果称为生产路径验活。

原合并证据：配置L1（39表零丢行）、L2零覆盖、Reward零串列、L4明确覆盖2笔合并无Pack撞号、双父i18n及未改行检查通过。本WT ExportTable exit0、三签名齐、无Exception/Traceback；客户端离线编译0错/305警告，服务端GameServer.Hotfix编译0错/3187警告，规则47/47，完整proto gate通过。新版仅同步TABLE_DATA_VERSION，MESSAGE_VERSION仍2670，业务与TSV沿用上述有效证据。

四份ProtoGen MD5对账：最新入库候选577、新导586；候选与新导49项不同，新导586份自校验0错。合后目标正式导表必须重建，旧入库bytes不等于最新TSV产物；本轮未手动触发Jenkins/jolt，未提交临时导表生成物，未操作共享Unity或主仓工作区。

## 下一步

Maintainer合!5439 → 回读merged与merge_commit_sha → fetch dev并核289efbdc796祖先关系 → 正式重导上述49项 → 按发布窗口核客户端/服务端发布范围。含协议与客户端/主程序变更，不能仅靠配置热更；DLC/整包细分仍未核。所有WT/中间文件保留。

构建环境经验：ProtogenCli需稀疏包含TFWCore/Editor与protobuf包；本机无symlink权限，本WT用同WT目录Junction；common.targets分析器DLL路径固定到WT默认bin，先构建分析器再用D盘artifacts。L4日期必须明确00:00或使用前一天+提交范围，禁止0笔合并假通过。

## 最新续接（用户明确授权合入dev）

候选289efbdc796在原961bdc1263f上合入dev71441a42deb；其后7d376b9c023仅改TABLE_DATA_VERSION。17个生成物冲突（MD5+16语bytes）按官方保留目标dev占位，不选边覆盖TSV。最终539文件、整文件删除0、35运维文件与dev一致。42表L1零丢行；最新客户端再次0错/305警告；DK增量BLOCKING=0/WARN=0，4项存量不扩增。候选配置与独立导表树仅Text分组不同，105842key/16语最终值一致。生成物须合后正式重导（49项差异）。

独立复验工作区D:/X3Merge_df2dev_20261111/fresh：535a73d1c48+3c85f25acd8，0冲突；合后ExportTable exit0三签名齐、0异常，42表零丢行。预演停留在未提交合并态留证，不作为发布分支；其Text重分组出现更多重复源行，故沿用候选原分组（最终16语值一致）。

GitLab最终回读!5439 opened/mergeable/has_conflicts=false/user.can_merge=false；带SHA合并API再次HTTP401，merge_commit_sha=null。用户已授权，剩余阻塞是权限，无需重复征询；由Maintainer点合后继续祖先+正式导表验证。最近整支df→dev是11月5日!5124；11月11日00:11是dev→df，不能当成昨日已整支发版。

## 用户最新发布决定：团购暂不上线，代码可合

不同现金订单第二笔挂起风险已静态确认，未修复；用户明确选择暂不上黑五团购150501、先合代码。!5439恢复非草稿/mergeable/无冲突，仍待Maintainer权限。TC0无自动开期，无需改IsOn；未操作或核查iGame线上实例。详情见团购现金重复付款_上线阻塞.md，黑五上线前唯一清单已标暂缓。退款闭环验证后才可重新确认开放。

## 主合并已完成、另开支付BUG修复

!5439已于20:31:06合入dev，GitLab merge_commit_sha=e5e23b78d1078a02eaf1d89d13dae222972ae650，289efbdc796已核为dev祖先；旧的待Maintainer状态现已失效。用户明确要求修复团购BUG再提独立MR，不禁用活动；修复接管见团购现金重复付款修复_20261111/README.md。目前新增回归4FAIL/8PASS，尚待第二笔实付款收费规则确认，未修改生产代码/配置、未提修复MR。

## 支付BUG修复现役单!5446

用户已确认第二笔有效付款补发礼包本体、团购权益一次。本次7文件修复提交dbbb8517ece已推、!5446→dev无冲突可合，尚未合/部署。28新回归通过、Hotfix编译0错；附加18既有测试失败单列。配置和活动开关未改。详情见团购现金重复付款修复_20261111/README.md；前文待用户选择收费口径的状态已失效，活动上线保护仍待沙盒验证后解除。
