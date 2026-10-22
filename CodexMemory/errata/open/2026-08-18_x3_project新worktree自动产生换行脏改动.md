# x3-project新worktree自动产生换行脏改动

- 日期：2026-08-18
- 现象：从origin/dev_festival新建完整worktree后，server/Tools/Robot/make-links.bat与make-links.sh立即显示仅CRLF/LF变化，且.githooks/post-commit为未跟踪；即便worktree add时临时禁用hooks仍复现。
- 根因：仓库checkout/attributes与worktree根文件物化会改写这两个脚本换行并暴露本地hook文件，完整worktree无法作为干净合并目标。
- 处理：不还原、不提交这些非本案改动；保留原worktree，另建只包含纪念卡资源目录的sparse worktree，在干净索引上完成merge，并按commit diff与远端SHA验证。
- 状态：已修正

- 再犯 2026-08-21：x3-project worktree add 输出 9 万文件进度，工具调用结束时只检出约11%，新工作树表现为海量 tracked 删除和 untracked 文件。

- 再犯 2026-08-25：新建worktree的checkout只到4%，git status显示大量tracked删除与半检出的untracked目录。
