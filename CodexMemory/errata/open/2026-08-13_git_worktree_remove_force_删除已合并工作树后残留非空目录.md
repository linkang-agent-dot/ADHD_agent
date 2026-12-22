# git worktree remove --force 删除已合并工作树后残留非空目录

- 日期：2026-08-13
- 现象：清理 flashsale worktree 时 Git 已开始删除，但最终报 Directory not empty 并中断后续批次。
- 根因：工作树含未跟踪 hook/文件或 Windows 文件占用，Git 无法清空末尾残留目录。
- 处理：先复核 worktree 注册状态和残留精确路径；若已注销且目标仍在白名单内，用 PowerShell Remove-Item -LiteralPath 定点清理，再继续剩余目标。
- 状态：已修正

- 再犯 2026-08-17：git worktree remove --force 已处理元数据但报 Directory not empty

- 再犯 2026-08-18：移除memorial-runtime worktree时Git返回Directory not empty

- 再犯 2026-08-28：对已确认的x3-local-3080 worktree执行git worktree remove --force时，Git在Windows上报failed to delete: Invalid argument并中止后续删除。

- 再犯 2026-10-29：三个worktree经git remove后登记消失但C盘仍残留约1.59GB目录，先前汇报清理效果偏乐观

- 再犯 2026-11-02：清理已授权regatta工作树，git worktree remove移除登记后报Directory not empty，磁盘仍有server和x3-docs等残留。

- 再犯 2026-11-02：两个隔离官方导表均在protoc阶段报中文输出路径No such file or directory，TSV和业务校验已跑过。

- 再犯 2026-12-01：本次只读代码审查用 Windows rg 读取未物化的目录和参数中的文件通配符，返回路径错误。
