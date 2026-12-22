# X3 主仓提交被 gdconfig 子模块未提交改动拦截

- 日期：2026-08-11
- 任务：推送纪念卡 84/85 首轮代码与正式配置
- 现象：客户端文件已精确暂存，但 `git commit` 被钩子拒绝，提示先处理 `gdconfig` 内 5 个未提交 TSV。
- 根因：本机同时存在独立配置仓 `C:\x3\gdconfig` 与主仓子模块 `C:\x3-project\gdconfig`。正式配置在前者提交后，后者仍留着较早版本的同批 TSV；主仓钩子实际检查后者，因此仍判定配置未提交。
- 处理：保留已暂存客户端文件；先在 `C:\x3\gdconfig` 提交并推送正式配置，再把 `C:\x3-project\gdconfig` 的旧版差异存入可恢复 stash，快进至已推送提交，最后回主仓提交代码。后续双仓任务开工先明确“正式配置仓”和“主仓钩子检查仓”是否为同一路径。
- 状态：已修正

- 再犯 2026-08-17：切到gdconfig worktree后仍用x3-project相对脚本路径，且假定tsv位于仓库根，导致文件不存在

- 再犯 2026-08-18：执行git submodule update复位gdconfig时提示没有可用URL。

- 再犯 2026-08-19：git commit 使用 fix: 前缀被项目提交钩子拒绝，未生成提交

- 再犯 2026-08-27：git commit 提示 changes not staged，未生成提交。

- 再犯 2026-08-28：先在代码仓检查代码 commit 后，复用同一命令检查配置 commit，git 报 Not a valid commit

- 再犯 2026-10-29：在 x3-project 根执行 python scripts/pre_push_check.py，因文件实际在 gdconfig/scripts 而报找不到

- 再犯 2026-12-03：直接传主仓根，预检 git show 查了根目录 tsv 路径并失败
