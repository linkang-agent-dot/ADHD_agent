# v3：合服迁入公会回拉与结算修复

本次修复截图审查的问题。原 MR !4726 已合入 master，因此从最新 master 89199cbfa2e 建后续分支，已提交并推送：[MR !4738](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4738)，commit `3d1da179e97f46f56036bcd5591bfc94f69781b5`。MR 状态 opened / can_be_merged，尚未合入、未操作生产。原补丁基座与源码哈希保留在 manifest，新增交付分支和推送证据已更新。

- 已有 v2：使用 `基于v2_合服结算增量修复.patch`（1 个业务文件 + 1 个测试文件）。
- 从 master 基座 8fdb7e6b6b3 开始：使用 `基于master_远航赛自动恢复完整修复_v3.patch`（3 个业务文件 + 2 个测试文件）。两个补丁不能重复叠加。
- 业务只在 GameServer.Hotfix：按本服现存公会 ID 与 reportedUnionIds 并集回拉，避免 Center 按旧服号漏结果；两者皆空保持 Center 按服号查询的兜底。
- 热更清除旧 mDispatchedSettle 完成标记，完整回拉成功前继续定时重试。结算继续走原段位历史和邮件防重路径；不依赖比赛期补报名。
- 本轮新增 8 个场景（恢复用例共 32 个）：迁入公会比赛、迁入公会结算、本地报名集为空的结算、结算回拉失败重试、旧完成标记热更后失败重试、多公会空报名集、仅已报名集合、完全空集合按服兜底。执行真实 Center/GS/公会业务方法及真实 ApplyGuildRegattaSettle，仅替换存储/网络/邮件边界。
- 相关回归 63/63；完整 Hotfix 编译 0 error / 2007 warning；两份补丁反向适用检查均 exit 0。原始红绿日志、源码和哈希见本目录与 manifest.json。
- 生产验收仍须核查迁入公会段位历史与奖励邮件、故障公会恢复及玩家实际任务链路。本地编译 DLL 不作为生产发布包。

为什么采用 ID 并集：公会 ID 在合服后保持身份；Center 的 serverId 可能尚未更新。只用 reportedUnionIds 会重新引入漏报/空记录无法恢复；只用当前 serverId 会漏迁入公会；结算期靠重报名无法补救。

最新 master 复验：通过已编译测试工具加载新工作树的真实业务源码，63/63 通过（`merge-settlement-latest-master-tests.log`）。新工作树=`C:\x3p-wt-regatta-merge-settle-fix-20261030`；原 startup-fix 工作树留存同内容未提交修改，不再作为本次 MR 提交入口。
