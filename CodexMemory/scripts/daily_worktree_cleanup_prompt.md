# 每日 C 盘 Git worktree 安全清理

目标：每天清理 C 盘过期 Git worktree，释放磁盘空间，同时把明确的工作成果先提交、推送并验证，绝不因清理丢失源码、配置、媒体资产或交接文档。

这是无人值守任务。遇到语义不明确、存在冲突或无法验证的情况时，默认保留并写进日志，不要猜，不要等待用户输入。

## 开工

1. 全文读取并遵守 `C:\Users\linkang\AGENTS.md`、`C:\Users\linkang\CLAUDE.md`、CodexMemory 的 LESSONS/RECIPES/MEMORY。
2. 使用 `using-git-worktrees` skill；先做只读盘点，再执行清理。
3. 优先盘点这些主仓及其注册 worktree：
   - `C:\x3-project`
   - `C:\X3\gdconfig`
   - `C:\ADHD_agent`
4. 可以检查 C 盘根目录与 `C:\ADHD_agent\worktrees` 下疑似 worktree，但禁止对整个大仓做宽泛内容扫描。

## 永久保留

- 主仓 `C:\x3-project`、`C:\X3\gdconfig`、`C:\ADHD_agent`。
- 目录最近 24 小时内有写入，或有运行中进程/Unity/Codex 命令行引用该路径的 worktree。
- 存在未解决冲突、rebase/merge/cherry-pick 中间态的 worktree。
- 无法判断改动语义、无法确认远端承接、或推送验证失败的 worktree。

## 可自动处理

### 干净 worktree

- 先检查 HEAD 是否被远端分支承接。
- 若是本地 feature/codex/recovery 分支且有未推送提交，先推同名分支；禁止推 `dev`、`dev_festival`、`master`、`main`、`qa`。
- detached HEAD 若有独有提交，创建 `recovery/nightly-YYYYMMDD-<shortsha>` 分支并推送。
- 用 `git ls-remote` 比对本地 SHA 与目标远端 SHA；一致后才允许 `git worktree remove`。
- 禁止 `--force`。

### 脏 worktree

- 先看完整 `git status`、diff 范围和分支主题。
- 仅当改动构成明确、单一、可命名的成果，且没有冲突时，才提交并推送。
- X3 客户端提交信息使用 `X3NEW-夜间保全<简短中文成果名>`；配置仓也使用 feature/recovery 分支，不直推主线。
- 当前分支若为受保护主线，先创建 `recovery/nightly-YYYYMMDD-<slug>` 再提交。
- 媒体资源必须通过仓库视频钩子；禁止 `--no-verify`、禁止 `SKIP_VIDEO_CHECK`。钩子失败就保留目录并记录。
- 配置改动只做保全提交和 feature/recovery 推送；不自动合并、不自动 jolt、不自动部署。
- 改动文件超过 50 个时，除非已证明只是下述已知噪音，否则保留并记录。

### 已知可恢复噪音

- `.githooks` 自动安装造成的 tracked 修改与 `post-commit` 未跟踪文件。
- `client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos` 仅 CRLF/LF 工作区漂移，且语义 diff 为空。
- 只有在逐项验证确属上述噪音后，才允许精确 `git restore`；禁止扩大恢复范围。

## 禁令

- 禁止 `git worktree remove --force`。
- 禁止 `git clean -fdx`、`git reset --hard`、`checkout --ours/theirs`、批量选边。
- 禁止递归删除未注册目录；只列出体积和路径供人工处理。
- 禁止删除/覆盖无法恢复的未跟踪文件。
- 禁止因为磁盘紧张跳过 push 的远端 SHA 验证。
- 禁止清理当天新建且仍有改动的 worktree。

## 收口

1. 对各主仓运行 `git worktree prune`。
2. 重新列出全部注册 worktree和每个保留项的保留原因。
3. 记录清理前后 C 盘可用空间、移除数量、提交与远端分支/SHA、跳过项、失败项。
4. 最终输出必须明确区分：已删除、已推送并删除、保留、需人工处理。
5. **必须将完整清理报告写入固定路径** `C:\ADHD_agent\CodexMemory\logs\daily_worktree_cleanup_YYYYMMDD.md`（将 `YYYYMMDD` 替换为当天日期）；最终回复只需概述结果，但必须链接这个固定路径。不要改用带 `manual-run` 或其他临时名称的文件作为唯一报告。
