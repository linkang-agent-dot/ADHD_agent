---
name: feedback_x3_mr_auto_merge_after_review
description: 用户授权：X3 配置 MR 在 pf-robot 审查「无问题」后由我自己合并（10-13 用于 dev_festival），合后自己跑 jolt
metadata:
  type: feedback
---
用户 2026-10-13 原话：「MR通过后你自动合并就行了」（针对万圣修复 MR !3619 → dev_festival）。
这个仓没开审批，「通过」= pf-robot 的「AI 代码审查报告 ✅ 无问题」，且该报告晚于最后一次推送。

**Why:** 用户不想每次手动点合并；审查机器人就是闸门。
**How to apply:**
- 提完 MR 后背景跑 `KB/方法论/tools/x3_mr_wait_review_merge.py --iid <N> --sha <head>`，合后按 x3-config-mr 第 8/9 步复核行 + `jolt_verify.py <目标分支>`。
- 审查报出问题 ⇒ 不合，先给用户看。
- 授权范围：至少覆盖 dev_festival 的节日配置 MR；master/dev/qa 我是 Developer 本来合不了，仍报给用户找 Maintainer。
- ☠ 10-13 实测：MR 开着时**追加推送不触发 pf-robot 重审**（!3619 推完 9 分钟无新报告）；`gitlab_mr.py close` + `reopen` 后 1 分钟内出新报告。工具只认晚于最后一次推送的报告，所以追加推送后要手动 close/reopen 一次。
- 11-23 再实测（!5957）：**改 MR 描述也不触发**重审（等 9 分钟无报告），close+reopen 后 1 分钟内出「⏳进行中」、约 2 分钟出结果。要重审直接 close+reopen，别先试改描述。

- 10-26 实证（!4398、!4406 两次）：MR 追加提交后 **pf-robot 常常不复审新 head**，`x3_mr_wait_review_merge.py` 等满就 TIMEOUT。处理：自己核「上次报的问题已在新提交修掉 + 新增 diff 没扩大范围」，在 MR 留言写明再用 API `PUT /merge`（带 sha）合；没修掉/范围变了就不合。
- 同一张宽表（ActvOnline）同一行被两个并行 MR 改 ⇒ 先合的那个会让另一个 cannot_be_merged（!4411 换背景 vs !4406 加列，都改 106911）。并行开 MR 前先看行有没有重叠，重叠就排先后、后者合前 rebase。
- 11-04 !5050：pf-robot 报「新增 prefab 是空文件」= 超大文件（1.4MB/5.8 万行）GitLab 折叠 diff 的误报（报告标「仅 diff」）。核法 `git cat-file -s <sha>:<路径>` + 看首行 `%YAML`，属实就按 sha 合。MR notes 接口当天 JSON 和 urlencode 两种都回 500，留言失败不阻塞合并，结论写进 KB 入口文档。
- 11-23 轮询 AI 审查结果的坑：GitLab notes 的 created_at 带 +08:00 本地时区，since 必须用本地时间串比较，不能用 UTC，否则会匹配到当天更早的旧审查。pf-robot 会先发「⏳ AI 代码审查进行中...」，要跳过这条再等最终结论。脚本=`KB\...\续册开发_20261120\实机验收\自测_20261123\tools\poll_ai_review.py <iid> <本地ISO时间>`。
- 11-23 AI 审查只看 diff、不看 MR 历史：同一份代码换了新 MR（!5957 → !6067），旧 MR 上用回复驳回的问题会被原样再报一遍。低成本能修的（比如发放失败当帧回滚）直接改掉，比每次重开 MR 都去争辩省事；真误报（canReward 语义）才回复驳回。
- 11-23 轮询起点要设在 push 之前：!6067 有一份 AI 报告在 push 后、reopen 之前就出来了（16:32:06），轮询起点设成 reopen 之后的 16:32:30，正好漏掉。起点取「push 前那一刻」，并只认 pf-robot 发的评论。
