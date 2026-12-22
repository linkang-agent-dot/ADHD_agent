# 稀疏worktree误跑全仓git lfs fsck

- 日期：2026-08-18
- 现象：在客户端稀疏worktree执行git lfs fsck，大量未检出文件被报openError，历史非pointer文件被报unexpectedGitObject，并提示将对象移动到共享.git/lfs/bad
- 根因：全仓LFS fsck不适用于稀疏检出工作树，且x3仓存在历史LFS规则不一致；命令可能影响所有worktree共享的LFS对象库
- 处理：立即审计.git/lfs/bad和objects；如有可逆移动则恢复原对象位置。后续只对本次新增/变更LFS路径逐项验证pointer和对象存在，不再全仓fsck
- 状态：已修正

- 再犯 2026-08-26：全量 worktree 检出后产生无关 LFS 修改，git rebase --autostash 创建 stash 后仍因未暂存变化失败
