# 本机 Git LFS 不支持 fetch --object-id

- 日期：2026-08-14
- 现象：尝试按 OID 拉取最新 dev 的 i18n 对象时 git lfs 报 unknown flag --object-id
- 根因：沿用了新版 Git LFS CLI 参数，本机旧版仅支持按 ref 和 include 拉取
- 处理：改用临时本地引用指向 origin/dev，再执行 git lfs fetch origin <ref> --include=<path>，或在隔离 worktree checkout 触发 smudge
- 状态：已修正

- 再犯 2026-08-14：执行 git lfs fetch origin master 时返回 Invalid ref argument: [master]；本仓只有 origin/master，没有本地 master。

- 再犯 2026-08-26：为拉取指定HeroSkin LFS对象时调用--object-id，当前git-lfs版本报unknown flag
