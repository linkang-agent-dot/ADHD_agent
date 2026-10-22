# git worktree remove --force 删除已合并工作树后残留非空目录

- 日期：2026-08-13
- 现象：清理 flashsale worktree 时 Git 已开始删除，但最终报 Directory not empty 并中断后续批次。
- 根因：工作树含未跟踪 hook/文件或 Windows 文件占用，Git 无法清空末尾残留目录。
- 处理：先复核 worktree 注册状态和残留精确路径；若已注销且目标仍在白名单内，用 PowerShell Remove-Item -LiteralPath 定点清理，再继续剩余目标。
- 状态：已修正

- 再犯 2026-08-17：git worktree remove --force 已处理元数据但报 Directory not empty

- 再犯 2026-08-18：移除memorial-runtime worktree时Git返回Directory not empty
