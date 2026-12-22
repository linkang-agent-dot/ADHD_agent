# 公会远航赛期末结算修复

状态：已提 [!6269 → master](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6269)，仅产品和回归 2 文件。远端源分支和 MR head 均为 `bd081e9048a63c31c885f8d6fb5cb736390d2f40`，可合入且未自动合并。独立工作树 `D:/X3Worktrees/regatta-settlement-master-20261126`，未上线。

二期历史段位修复另交 `D:/CodexEvidence/GuildRegattaSettlement_20261126/phase2-rank-repair/`。成功任务记分按本期配置复算 251 个青铜升白银候选，349 个观测公会不变。测试号 4 笔/1,020 分全量核回，不影响名单。预检脚本与冻结输入齐全，未回读实际当前公会段位、未执行生产修改，不夹带首期或发奖。24 个公会跨服报分，必须按当前实际公会归属定位。

二期执行入口另提 [!6275 → master](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6275)。回读 `17ff3686946` 无冲突、未合并，GameServer.Hotfix 整体编译 0 错，域/落盘分支测试 14 过，回执导入及预检测试 7 过。正式 iGame 只读抽查单 14958 待审批，0 回执；`PRODUCTION_RUNBOOK.md` 是二期线上接管入口。需 GameServer 正式热更装载专用入口，无客户端或主程序集变更。0 正式段位写入、0 发奖。

## 关键改动

- `UnionActivityMeta.cs` 只给远航赛公会条目赋跨服活动的展示截止时间，不修改榜类型或榜 ID。自然到期仍置 `actvFinish`，加分入口继续用 `IsGuildRegattaRunning` 拒绝期末请求。保留条目是为 Center 的 Settled 回包写段位和发公会榜奖。
- 已创建的旧条目在非强制清理前修正过早的截止时间，优先采用匹配期次的服务器活动快照；快照缺失则沿用正式展示期计算。强制移除与其他公会活动保持原逻辑。
- 以前两期条目已删除为前提，不能指望仅上线此补丁就重建旧段位或补发。必须另按各期冻结的组榜、参加成员和奖励档位审计重建；不能拿本期现行积分门槛替代旧期配置。

## 验证

同一套 56 个用例，原 SHA 的 4 个自然到期用例因公会记录先删而红，其余 52 项通过；补丁后 56/56 通过。覆盖新建、旧条目及已结束旧条目、服务器快照缺失、停止计分、公会榜奖只发一次、新段位带入下一期、到展示截止后可清理、强制移除和其他榜不变。复用了真实 GameServer 生命周期、回拉和段位落地方法，事件时间、Center 回包及邮件端为测试替身，不等同真实跨服联调或完整 Hotfix 构建。

- 补丁 `D:/CodexEvidence/GuildRegattaSettlement_20261126/regatta-settlement-master.patch`，仅产品代码和回归测试两个文件。`git diff --check` 与反向应用检查均通过。
- 红绿日志和 TRX 分别为证据目录下的 `red-verified.log`、`green-verified.log` 及其同名子目录。`regatta-focused.csproj` 是隔离的测试入口，以 `X3_TEST_SOURCE_ROOT` 指向真实待核源码。冻结旧版只供探针读取，禁让 SDK 默认递归编译证据目录。
- 发布前在测试服跑自然到期，验证 GameServer 的 `GuildRegatta settle union`、下一期新段位及公会榜邮件 1000062 的实际收件。真实运行未做，未操作 Unity、配置和线上环境。
