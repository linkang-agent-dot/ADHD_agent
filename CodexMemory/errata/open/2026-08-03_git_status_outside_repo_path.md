# git status 不能检查仓库外绝对路径

- 日期：2026-08-03
- 任务：Codex skill 清理收工检查
- 现象：在 `C:\ADHD_agent` 执行 `git status -- C:\Users\linkang\.agents\skills\...` 返回 path outside repository。
- 根因：`git status` 的 pathspec 只能指向当前仓库工作树内路径。
- 处理：仓库外 Codex skill 用 `Test-Path`、`Get-Item` 和哈希检查；Git 只检查 `C:\ADHD_agent` 内的同步器、报告与隔离规则。
- 状态：open

- 再犯（由 2026-08-03_pytest_repo_import_workdir.md 合并，2026-08-11）

- 再犯（由 2026-08-12_x3_config_export_skill_path_case_mismatch.md 合并，2026-08-12）

- 再犯 2026-08-17：直接读取C:\ADHD_agent\.gitattributes导致路径不存在错误。

- 再犯 2026-08-19：git worktree list 在 C:\\Users\\linkang 执行报 not a git repository

- 再犯 2026-08-20：在 C:\Users\linkang 工作目录执行复合查询时，第二条 git log 未指定 -C，报 not a git repository

- 再犯 2026-08-25：在 D:\UGit\X2-in-game-assets 直接执行 git 命令，返回 not a git repository

- 再犯 2026-08-26：Copy-Item恢复两个prefab成功后，同一命令末尾git status因工作目录仍在C:\Users\linkang而报not a git repository。
