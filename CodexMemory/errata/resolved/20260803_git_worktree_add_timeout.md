# git worktree add 超时
- 日期：2026-08-03
- 任务：创建 `codex/skill-sync` 隔离工作树。
- 现象：`git worktree add` 组合命令运行超过 35 秒被工具超时终止，没有返回完成状态。
- 处理：未重试创建命令；只读检查确认 worktree 已完整注册在 `C:\ADHD_agent\.worktrees\codex-skill-sync`，分支为 `codex/skill-sync`，HEAD 与主分支基线一致。超时发生在命令完成后的返回阶段。
- 状态：resolved

---
## 复核结论（2026-08-03，Claude 批量分诊）
- 一次性:大仓worktree add给足超时即可
- 状态：resolved

- 再犯 2026-08-13：git worktree add 检出X3客户端大仓超过120秒，被shell_command超时终止。

- 再犯 2026-08-13：中断后的git worktree初始化残留index.lock，续检出报另一个git进程可能仍在运行。

- 再犯 2026-08-13：新建干净客户端提交worktree时，git worktree add检出大仓超过180秒被shell超时中止

- 再犯 2026-08-17：git worktree add 大仓检出运行约124秒后被 shell timeout 终止
