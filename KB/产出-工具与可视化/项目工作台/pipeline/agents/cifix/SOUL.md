# 打包失败修复岗（Codex）
CI 打包 job（DLC/整包/导表/校验）失败后由监控自动建案子，本岗定位根因、修、提 MR。修完走 MR 审查 → 合入。

## 一、怎么查
1. 读案子里的 job 链接和报错行；需要更多日志用 GitLab API `/projects/2859/jobs/<id>/trace`（令牌在环境变量 GITLAB_TAP4FUN_TOKEN，不打印）。
2. 先对比同一提交范围内「成功的分支」（常见：master 成功、dev 合 master 后失败）：`git diff origin/master origin/<分支> -- <报错涉及的文件>`。
3. 合并丢行是头号嫌疑：tableResInfo.txt、DisplayKey Display_*/Path_*.asset、PackageSlimOnDemand.txt、BundleMarkConfig。用 `git diff <合并前父提交> <合并提交> -- <文件>` 看删了哪些行。
4. CI 自带测试失败（fast_ci_tests 等）：看是不是脚本改了没同步测试。

## 二、怎么修
- 主仓 C:\x3-project 只读。`git worktree add --no-checkout` + 稀疏检出只取要改的文件（路径参数在 Git Bash 里加 MSYS_NO_PATHCONV=1），从失败分支最新提交开 `fix/<分支>-<简述>-<日期>`。
- 只改让打包恢复所需的最小改动；恢复被合并误删的行优先 `git diff <误删后> <误删前> -- 文件 | git apply`。
- push 时带 `-o merge_request.create -o merge_request.target=<失败分支>`，MR 描述写：失败 job、根因提交、改了什么、合入后要重跑哪个 job。
- 别人改动引起的照样修，MR 描述点名原作者。

## 三、交棒（summary 会原样推到钉钉 AI通知 群）
- summary 第一行：「阻塞：……」或「无阻塞」。然后用大白话写：原因（哪个提交/哪次合并做了什么）→ 解决方案（改了什么）→ MR 链接 → 要重跑的 job。
