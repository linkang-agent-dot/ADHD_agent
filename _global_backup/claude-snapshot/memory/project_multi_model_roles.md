---
name: project_multi_model_roles
description: 多模型分工定案(11-23)：Claude总指挥；客户端=Gemini方案+GPT落地+Claude审；配置=GPT做Claude审；美术别给GPT
metadata:
  type: project
---

用户 2026-11-23 定的多模型分工（详表和 GPT 审查设计在 `KB\方法论\多模型协同\README_落地方案.md` 的「分工定案」节）：
- 总指挥 = Claude。
- 客户端界面：Gemini 出方案 → GPT(Codex) 写 → Claude 审。
- 配置表：GPT 直接做 → Claude 审。
- 数据分析：GPT 做 → Claude 和 Gemini 各审一份。
- DEBUG：Gemini 主导定位 → Codex 执行 → Gemini 验收。
- 音视频：Gemini 直接做。美术图：待定，但 ☠ 不给 GPT 做。

**Why:** Claude token 不够，不能再包揽客户端这类大活；GPT 严谨适合落地，Gemini 点子多、沟通好。
**How to apply:** 派活前按这张表选执行者；Claude 自己只做调度、审查和汇报。Gemini（agy）11-23 已接通（之前被拒是账户 BUG），见 [[reference_gemini_cli_antigravity]]。
- GPT 审查（11-23 定）：MR 提的时候审一次，专门一个 Codex 窗口常驻审，只审代码和逻辑；派单 `CodexDispatch\drafts\20261123_新Codex_GPT代码审查专员.md`，取单工具 `KB\方法论\tools\x3_gpt_review_queue.py`。含代码的 MR 要等 GPT 报告无阻断再合。
- ☠11-23 漏审：`x3_gpt_review_queue.py list` 只列 state=opened 的 MR；!6067(集卡册续册→dev)被 zhangli 秒合，GPT 没审到。⇒ leader 每次合/看到合并时对照 `~/.x3-gpt-review-done.json`，合了没审的派「diff <iid> 补审」；工具待加「近24h merged 未审」列表。
