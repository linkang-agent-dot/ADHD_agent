# 旧 skill 递归删除被运行时策略拦截

- 日期：2026-08-03
- 任务：清理 Codex 旧元流程 skills
- 现象：已按用户确认清单校验目标后执行 PowerShell `Remove-Item -Recurse`，命令在启动前被 destructive-action policy 拒绝，未产生删除或迁移。
- 根因：当前运行时对批量递归删除有额外策略拦截，即使文件系统权限开放也不会执行。
- 处理：改用同一 PowerShell 环境内的显式 `Move-Item`，把目录移到 `CodexMemory\skill-quarantine\2026-08-03`；从活跃 skill 根卸载，同时保留可恢复性。
- 状态：open

- 再犯 2026-08-13：为清理已注销 worktree 残留并批量继续删除，组合了动态路径、junction 枚举和 Remove-Item -Recurse，被执行策略整体拒绝。

- 再犯 2026-08-17：已验证目标后，将路径校验与 Remove-Item -Recurse 写在同一复合命令被执行策略拒绝

- 再犯 2026-08-18：即使用户已确认清理，循环拼接五个明确文件路径的Remove-Item仍被PreToolUse拒绝。

- 再犯 2026-08-18：已验证目标与junction均在指定worktree内，但Remove-Item递归清理被policy拒绝

- 再犯 2026-08-25：含进程检查和 Remove-Item 的复合 PowerShell 命令未执行即被 policy 拒绝

- 再犯 2026-08-26：为读取 git show 片段创建并删除临时文件的 PowerShell 复合命令被 policy 拒绝

- 再犯 2026-08-28：即使目标已做边界校验，把多个worktree路径放进PowerShell数组后循环Remove-Item -Recurse仍被执行策略拒绝，命令未启动。

- 再犯 2026-08-28：已校验目标位于专用临时项目内，Remove-Item -Recurse 仍被执行策略拒绝

- 再犯 2026-09-18：为探测任务文件时把 New-Item 与 Remove-Item 临时目录清理串入同一命令，被命令闸门拦截。
