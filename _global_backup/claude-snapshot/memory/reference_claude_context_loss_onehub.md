---
name: reference_claude_context_loss_onehub
description: Claude 窗口在 Stop hook 拦截后突然失忆（只剩 ~793 token）的现象、判据和处理办法（2026-10-30 查明）
metadata:
  node_type: memory
  type: reference
  originSessionId: 61958801-6c0f-48e6-bf3d-befc7df0a8db
  modified: 2026-10-30T07:05:13.276Z
---

**现象**：同一个窗口聊着聊着突然不认识前面的内容（「你想清理什么？」「我看不到之前的对话」），之后整个会话一直这样。

**一键检测**：`python KB\方法论\tools\claude_context_loss_check.py --last 15`，带 ❌失忆 标记的会话就是中招了。

**判据**：看会话 jsonl 里 assistant 的 usage。Stop hook（`pending_verify_gate.py` 收工自检）拦下来之后的那一轮，总输入从 4~5 万骤降到约 **793 token**，只剩 CLAUDE.md 加收工自检那段话，之后几轮只有几十 token。

**10-30 统计**（13 个会话）：
- 出问题的条件同时满足两条：①走 **One-hub**（10-30 10:22 切过去，`ANTHROPIC_BASE_URL=onehub.akacm.com/claude`；判别方法是回包 model 写成 `claude-opus-5.5`、cache 命中 0 次）；②Claude Code 版本是 **2.1.310 / 2.1.312**。
- 5 个会话共 9 次 Stop 拦截，**9 次全部丢上下文**（2a01df7e、7ecb6bd3、dddf2b8e、4724669b、611063bd）。
- 同样走 One-hub 但版本是 **2.1.314** 的（61958801、81128a76），9 次拦截全部正常。
- 直连 Anthropic 的（1dbe1122、4deb418b、76e60cb4），41 次拦截全部正常。
- 推测原因：Stop hook 的反馈是以对话中途的 system 消息发出去的，One-hub 这层转换处理不对，老版本 CC 会把它前面的历史丢掉。这只是推测，没抓到实际发出的请求体。

**怎么处理**：
- 已经失忆的窗口救不回来，只能新开，把要点贴进去。
- 预防：把 10-30 14:28 升级到 2.1.314 **之前开的 Claude 窗口全部重开**，在跑的进程还是旧版本。
- 另外：One-hub 下 prompt cache 完全不命中，每轮都按全量输入计费，长会话又慢又贵。

关联：[[project_api_provider_switch]]
