# task-checker 指定 agent_type 与全历史 fork 冲突

- 日期：2026-08-10
- 任务：独立验收提亚马特视频配置落地
- 现象：`spawn_agent` 同时传 `agent_type=task-checker` 与 `fork_turns=all`，工具拒绝并提示全历史 fork 会继承父 agent 类型。
- 根因：未遵守 agent 类型覆盖仅能搭配 `fork_turns=none` 或正整数窗口的接口约束。
- 处理：改用 `fork_turns=none`，在任务消息中显式提供全部验收路径与证据。
- 状态：open
