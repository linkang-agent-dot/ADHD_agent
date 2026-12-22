# Git restore 稀疏目录误用不存在的 --sparse 参数

- 日期：2026-08-18
- 现象：解决 sparse worktree 冲突时 git restore --sparse 报 unknown option
- 根因：把 git add 的 --sparse 参数记忆迁移到了 git restore；当前 Git restore 对应选项是 --ignore-skip-worktree-bits
- 处理：改用 git restore --ignore-skip-worktree-bits --ours，再用 git add --sparse 标记解决
- 状态：已修正

- 再犯 2026-08-25：git worktree add在9万文件检出到12%时工具会话结束，留下初始化锁与大量缺失文件；后续--no-checkout若不read-tree也显示全仓删除

- 再犯 2026-08-26：exec_command在git worktree add执行前即因workdir目录不存在报os error 267

- 再犯 2026-08-26：git worktree add --no-checkout 后执行 sparse-checkout init/set，status 将未检出的全仓文件标记为 D

- 再犯 2026-08-26：主仓已在 dev_festival 且本次文件范围明确，仍创建完整及稀疏 worktree，额外引发磁盘占满和清理成本

- 再犯 2026-08-31：exec_command在git worktree add执行前即因workdir不存在报目录名称无效

- 再犯 2026-09-01：exec_command 在启动 shell 前校验 workdir，目录尚未由同一命令创建导致 os error 267

- 再犯 2026-09-01：在非cone worktree执行git sparse-checkout add --no-cone，当前Git版本报unknown option

- 再犯 2026-10-29：在独立稀疏 worktree 对 x3-docs gitlink 执行 sparse-checkout add 报不是目录，submodule update 因稀疏跳过。
