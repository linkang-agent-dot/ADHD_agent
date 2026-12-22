---
name: feedback_codex_scope_fishing_web_df_only
description: 11-12 用户定 Codex/Claude 分工：Codex 只做钓鱼网页、不碰 dev/master；急事和 BUG 轮都给 Claude；钓鱼活动黑五不上线
metadata:
  type: feedback
---
用户 11-12 晚（连说几遍、很恼火）：
- 「钓鱼的用codex，急的事都用claude」→ 随即收窄「就是做做钓鱼网页」：Codex 的钓鱼活只限钓鱼网页原型（01a1ca97），不派钓鱼客户端/服务端 BUG 修复。
- 「codex不要碰dev master的内容」：任何 Codex 窗口不建/推 dev、master 分支，不追加 dev/master 合集 MR；dev/master 一律 Claude 窗口做。
- 「这轮内容你得找claude看」：复核/审查反馈出来的 BUG 轮交 Claude。
- 「钓鱼活动是不上的」：黑五钓鱼(3749/10072106~09)不上线，钓鱼存档迁移/日榜兼容类 BUG 不适用。
- 「你给claude也说啊」：用户的新口径要**同时**同步给所有相关 Claude 和 Codex 窗口，别只改一边。

- 「demo你给codex做」「别几把给claude做」：钓鱼网页的发 demo 也归 Codex 97（做网页的那个窗口自己发），别派 Claude。
- 「这轮修BUG不需要unity实机验证」（11-12 复核 BUG 轮）。

**Why:** leader 把钓鱼代码 BUG 和 dev/master 搬运派给了 Codex，用户反复纠正。
**How to apply:** 派单前先过这条；用户改口径时一次性广播给所有在跑窗口（Claude 用 SendMessage，Codex 用 dispatch.py）。见 [[project_codex_dispatch_leader]]。
