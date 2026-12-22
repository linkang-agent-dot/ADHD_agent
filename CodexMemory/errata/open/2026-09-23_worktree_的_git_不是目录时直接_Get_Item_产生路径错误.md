# worktree 的 .git 不是目录时直接 Get-Item 产生路径错误

- 日期：2026-09-23
- 现象：用 Join-Path worktree .git 后直接 Get-Item，所有 linked worktree 的 .git 文件实际是 gitdir 指针，导致找不到项错误；未发生写入。
- 根因：把 linked worktree 的 .git 文件当成目录读取，未先用 git rev-parse --git-path HEAD 获取真实 git 元数据路径。
- 处理：后续通过 git -C <worktree> rev-parse --git-path HEAD，再对返回路径取 mtime。
- 状态：已修正

- 再犯 2026-10-05：worktree 中间态探测时，git rev-parse 的参数列中误插第二条 git 命令，出现 ambiguous argument git；随后改为逐路径获取 gitdir 并 Test-Path。

- 再犯 2026-11-17：git rev-parse --git-path lfs/objects返回worktrees私有目录，对象不存在，归档脚本assert停止。

- 再犯 2026-11-20：反向以合前HEAD为target且rev=WORKTREE时，工具用HEAD发现变更表，会选不到表
