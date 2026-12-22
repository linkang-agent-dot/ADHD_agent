# X3 dev 推送遇到远端并发推进

- 日期：2026-08-06
- 任务：马戏节排行榜排序与寻宝世界榜奖励调整
- 现象：本地提交 `ae459ae5` 后执行 `git push origin dev`，pre-push 检查无硬拦截，但远端因已有新提交返回 `fetch first`，非快进拒绝。
- 根因：开工时本地 `dev` 与 `origin/dev` 同步，但编辑/导表期间其他人向共享 `dev` 推送了新提交。
- 处理：不强推；先 fetch 并审查远端新增提交是否触碰本轮四张 TSV，再把本地单提交 rebase 到最新 `origin/dev`，重跑定向 diff/导表后推送。

## rebase 阶段 Reward TSV 冲突

- 现象：目标业务 ID 在远端未变，但 `git rebase origin/dev` 于 `Reward__Reward.tsv` 产生内容冲突；tsv_merge_pro 报 23 项需人工处理及一条 81901 内容守恒断言。
- 根因：本轮把 81901~81906 旧行替换为新 col0 段，同时远端在同一大表追加/调整了其他奖励行；按行三方合并无法自动证明“旧组删除 + 新组重建”与远端新增互不冲突。
- 处理：进入官方 `x3_skill_conflict.md` 流程，按 RewardID/ItemID 语义合并：保留远端全部非目标行，目标 81901~81908 使用本轮新结构；完成双向丢行审计和全量 ExportTable 后再继续 rebase。
- 状态：open

- 再犯 2026-08-17：git fetch origin main 120秒无输出，命令以124超时终止，后续远端差异检查未执行。

- 再犯 2026-08-19：feature 分支有无关已修改文件时执行 git rebase --autostash origin/dev，自动 stash 后仍报 unstaged changes，未开始 rebase

- 再犯 2026-08-25：在x3-project工作目录执行git show origin/dev:tsv/...，路径不存在，DK清单为空。

- 再犯 2026-08-27：git push 小型 TSV feature 分支在 pre_push_check 结束后，git-lfs 子进程持续数分钟无输出且远端分支未创建。

- 再犯 2026-11-23：dev源分支已推d449，按最新tip rebase后安全lease推送被pre-push拒绝，master已正常推
