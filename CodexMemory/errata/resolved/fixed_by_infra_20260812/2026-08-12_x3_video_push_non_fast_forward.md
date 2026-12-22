# X3 视频提交推送遇到远端前进

- 日期：2026-08-12
- 场景：提交提亚马特 `_0/_1` 双形态待机视频后推送 `dev_festival`。
- 错误：本地从 `1e3a8d47` 创建提交 `754876d4f38`，期间远端已前进到 `f51cc64b`，push 被 non-fast-forward 拒绝。
- 正确行为：禁止 force push；主工作区存在大量用户在途改动，也不直接 pull/rebase/autostash。使用隔离 worktree 基于远端最新分支 cherry-pick 本轮单一提交，验证后普通 push。
- 验收：远端 head 必须包含本轮提交内容；目标仅 `_0/_1` 两个视频；主工作区脏改动保持不变。
- worktree 绕道：`git worktree add + cherry-pick + push` 组合命令在大型 LFS 仓检出阶段超时，创建了不完整 worktree，状态呈大量删除。禁止在该状态继续 cherry-pick/push。改用独立 `GIT_INDEX_FILE`：从 `origin/dev_festival` 读树，仅写入本轮两个视频 blob，`write-tree + commit-tree` 生成单父提交，再验证 diff 只有两个路径后普通 push。
- 临时索引首条命令因内联引号复杂且包含清理步骤被工具策略拒绝，未执行。后续使用唯一的新索引文件名，不在同一命令中做删除清理，并把 object id 先赋变量后再调用 `update-index --cacheinfo`。

- 再犯（由 2026-08-12_制作期间dev_festival前进导致push非快进拒绝.md 合并，2026-08-12）

- 归档 2026-08-12：已由基建修复（push_verify_hook+LESSONS），详见 CodexMemory\FIXLOG.md
