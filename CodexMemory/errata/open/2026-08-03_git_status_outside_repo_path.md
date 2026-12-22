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

- 再犯 2026-08-28：目标文件rg成功后，尾部git status在C:\Users\linkang执行并报fatal: not a git repository

- 再犯 2026-08-28：按ActvOnline.bytes猜路径不存在；同一复合命令继续执行git status，落到了C:\ADHD_agent父仓并产生海量无关输出。

- 再犯 2026-09-01：继续查线上订单时直接使用了未验证的 C:\ADHD_agent\.cursor\skills\ai-to-sql 路径，rg 报目录不存在。

- 再犯 2026-09-04：在 C:\Users\linkang 工作目录里循环执行 git show，未显式切入 C:\x3-project，命令全部报 not a git repository。

- 再犯 2026-11-02：子代理只读调查读取不存在的.agents/skills/x3-logcli路径失败

- 再犯 2026-11-06：读取可选imagegen技能时误用.agents路径，该文件实际位于.codex/skills/.system。

- 再犯 2026-11-09：读取未验证的WT .agents/skills/gitlab-tap4fun/SKILL.md，目录不存在

- 再犯 2026-11-19：读取.agents/skills/x3-repo-displaykey/SKILL.md不存在

- 再犯 2026-11-22：错读.agents/skills/x3-logcli/SKILL.md不存在

- 再犯 2026-11-24：最终只读status误写C:/x3p-wt-4078-lock-dev-1123-r2，目录不存在
