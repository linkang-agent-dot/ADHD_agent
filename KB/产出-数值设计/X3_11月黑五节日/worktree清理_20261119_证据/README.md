# 5个 worktree 清理完成（2026-11-19）
用户已批准；不补导表。5棵均 status 干净、无未推提交，远端机器证据见 inventory.json。普通 git worktree remove 全部退出0，随后 prune；本地/远端分支不删除。

|删除路径（D:\X3Worktrees\）|HEAD|逻辑大小|
|---|---|---|
|elina-supreme-video-20261118|24a12390f3a4|15.82 MiB|
|supreme-plates-df-20261118|8d1b0259a449|10.11 MiB|
|bf-bugfix-bundle-dev-20261118|fecb06e69407|1133.59 MiB|
|regatta-merit-yaml-fix-20261118|c24556d40e29|10.22 MiB|
|dig-memcard-preview-20261118|dcc4c14b8b47|864.99 MiB|

保留目录：0。8条junction只拆链接，均指本worktree内部。ignored已压缩到 E:\CodexWorktreeEvidence\AutoCleanupRecovery\ApprovedCleanup_20261119，每个ZIP及manifest都保留，已逐项回读核SHA。
目录逻辑大小共 2,133,561,925 bytes（1.987 GiB）；D盘现场净增约2.018 GiB，包含并发任务影响，不把它当精确归因。
结束余量：C 23.042 GiB / D 9.809 GiB / E 56.445 GiB。完整回执见 result.json。
恢复：用保留的本地分支 git worktree add 回原路径，再按对应 ignored ZIP / manifest恢复。未经后续批准不清恢复包。
