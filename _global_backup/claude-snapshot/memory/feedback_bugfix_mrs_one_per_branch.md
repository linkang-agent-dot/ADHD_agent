---
name: feedback_bugfix_mrs_one_per_branch
description: 一轮审查/改BUG产生的多项修复，每条目标分支只提一个合集MR，不按问题拆多个MR
metadata:
  type: feedback
---
用户 2026-10-22 原话：「你可以把改BUG的MR统一成一个」（当时 Reward/ActvOnline 一路 + i18n 文案一路各要提 df/dev 两个 MR）。

**Why:** 多个小 MR 让 Maintainer 逐个点、还容易合到半成品；一轮修复本来就是一个决策包。
**How to apply:** 同一轮修复并行派多个 agent 时，只指定一个 agent 建 MR，其他 agent 只做到「本地分支 commit + 本地导表通过」，把分支/commit 交给它，用 `x3_row_sync_branch.py` 搬进来（numstat 对账 + i18n key 集合核对）。已建出的零散 MR 留言后关闭、换成合集 MR。范例：!4241(df)/!4242(dev)。关联 [[workflow_x3_protected_branch_mr]]

- 2026-10-29 再犯被纠：远航赛灰度修复我先零散开了 !4612/4613/4615/4616，用户「你全部修复整合一下到一个MR里面」「一个分支一个MR，别搞多了」⇒ 合成 master !4618 / dev !4619，零散的关掉。**开第二个同分支 MR 前先问自己：这一轮是不是已经有合集了，有就往合集分支上叠。** 注意：合集 MR 已合并后再推到它的源分支不会进目标分支（!4596 实证），要另开。
- ☠ 2026-10-29 同日第二次：!4618 开出 ~15 分钟就被 Maintainer 合了，我往源分支追加的 077b525 没进 master。**往已开 MR 的分支追加提交前，先 `gitlab_mr.py show` 看 state；还要加东西的一轮，先只推分支、做完再开 MR。**
