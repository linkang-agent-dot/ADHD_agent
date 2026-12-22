# x3-project新worktree自动产生换行脏改动

- 日期：2026-08-18
- 现象：从origin/dev_festival新建完整worktree后，server/Tools/Robot/make-links.bat与make-links.sh立即显示仅CRLF/LF变化，且.githooks/post-commit为未跟踪；即便worktree add时临时禁用hooks仍复现。
- 根因：仓库checkout/attributes与worktree根文件物化会改写这两个脚本换行并暴露本地hook文件，完整worktree无法作为干净合并目标。
- 处理：不还原、不提交这些非本案改动；保留原worktree，另建只包含纪念卡资源目录的sparse worktree，在干净索引上完成merge，并按commit diff与远端SHA验证。
- 状态：已修正

- 再犯 2026-08-21：x3-project worktree add 输出 9 万文件进度，工具调用结束时只检出约11%，新工作树表现为海量 tracked 删除和 untracked 文件。

- 再犯 2026-08-25：新建worktree的checkout只到4%，git status显示大量tracked删除与半检出的untracked目录。

- 再犯 2026-08-28：在新 worktree 运行 stop_gs --server_id 3080，报告无进程，但 3080 实际起自主仓 C:\x3-project

- 再犯 2026-09-01：提交周年主城ICON时pre-commit报未找到scripts/check_video_assets.py并拒绝commit

- 再犯 2026-10-29：从 CI 日志照抄 client/Tools/ScanTID/scan_tid.py 在稀疏 worktree 中读取失败。

- 再犯 2026-11-05：从H新建隔离WT并稀疏检出后，clean基线断言被四个.githooks文件M打断，无业务源码变化。

- 再犯 2026-11-24：读取C:\x3-project\.git\hooks\pre-commit不存在
