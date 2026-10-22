# L1 质检 Agent 与完整历史 fork 冲突

- 日期：2026-08-10
- 任务：对 X3 9 月至尊套装 Demo v3 做独立 UX 守门验收
- 现象：`spawn_agent` 同时指定 `agent_type=l1-game-ux-checker` 与 `fork_turns=all` 被运行时拒绝。
- 根因：带自定义 agent type 的子 Agent 不能使用完整历史 fork。
- 处理：改用有限最近轮次 fork，并在任务文本中显式提供目标路径、产品口径与验收点。
- 状态：open
