# 大型仓worktree初始化未结束就读status

- 日期：2026-08-21
- 现象：git worktree add在30秒工具等待后仍有git reset/git-lfs子进程后台运行；此时worktree索引尚未生成，仅有index.lock，git status误报整仓已删除与同名文件未跟踪。
- 根因：只等待了外层工具返回，没有核对git worktree add的子进程、worktree gitdir中的locked/index.lock以及正式index是否完成。
- 处理：X3大型仓创建worktree后按条件等待：确认相关git/git-lfs进程归零、gitdir/locked和index.lock消失、index存在且文件数与HEAD一致，之后才运行status；初始化中间态禁止reset或删锁。
- 状态：已修正

- 再犯 2026-08-24：git lfs status在保护冲突未解时调用update-index --refresh失败，提示needs merge

- 再犯 2026-08-25：重建隔离代码worktree索引时 git read-tree 被 index.lock 拒绝

- 再犯 2026-08-26：为保留ActvCrafting.bytes执行单文件git stash时提示.git/index.lock已存在，未能写入index

- 再犯 2026-09-01：git add/commit 报 worktrees/.../index.lock 已存在

- 再犯 2026-11-02：C盘0字节时git worktree remove在内部status刷新index.lock失败，清理尚未开始

- 再犯 2026-11-04：DK并集合并仍在运行，AO白名单已写盘后git add因index.lock失败；没有删锁或覆盖他人文件。

- 再犯 2026-12-02：同一个 worktree 并行获取暂存树时，一路命令被 index.lock 拦截
