# dev 专用工作树快进被仓库钩子拖到命令超时

- 日期：2026-08-04
- 场景：基于最新 origin/dev 重跑 X3 马戏节总体扫描。
- 现象：`git merge --ff-only origin/dev` 与后续扫描合在一个 120 秒 shell 调用中，命令被宿主以 exit 124 中止且没有实时输出。
- 原因：快进触发仓库钩子/后续处理耗时，且把快进、扫描、status 串在同一命令，无法判断卡在哪一步。
- 绕行：先单独检查 HEAD/status/merge 状态；若尚未快进，拆分执行并给足总超时，再单独跑扫描。
- 后续规则：X3 gdconfig 的 git merge/pull 与扫描不要放同一 shell 调用；仓库操作总超时至少 5 分钟，并在每步后独立取证。

- 再犯 2026-08-15：把多个可能零匹配的rg查询放在同一shell调用中，末项exit 1导致整次工具调用显示失败。

- 再犯 2026-08-15：对多个根目录循环执行rg --files，部分根无匹配导致整体shell最终exit 1。

- 再犯 2026-08-18：前三段ALL_OK后，第四段已启动但组合命令被60秒timeout截断

- 再犯 2026-08-18：将多个可能零命中的rg查询写在同一shell命令中，首个exit 1导致后续证据未返回

- 再犯 2026-08-19：git worktree add从最新dev拉LFS资源超过124秒，shell命令被超时终止

- 再犯 2026-08-19：git worktree add从最新dev拉约9万文件，首次前台命令超过124秒被shell超时，实际git-lfs仍在后台继续

- 再犯 2026-08-19：git worktree add 最新 dev 的完整 X3 仓库超过 120 秒，shell 命令被超时终止

- 再犯 2026-08-28：单一BUG修复分支从origin/dev创建，使用smart merge整分支合入dev_festival时出现两个与BUG无关的俱乐部代码冲突。

- 再犯 2026-11-12：合并提交成功但hook报告ProtogenCli.csproj不在稀疏WT，协议全量再生成校验未完成
