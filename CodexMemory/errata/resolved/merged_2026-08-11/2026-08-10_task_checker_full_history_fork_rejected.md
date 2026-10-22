# task-checker 指定 agent_type 时不能使用 full-history fork

- 日期：2026-08-10
- 任务：X3 海妖皮肤附属海兽与拖尾美需收工验收
- 现象：`spawn_agent` 同时传 `agent_type=task-checker` 与默认 `fork_turns=all`，工具拒绝并提示 full-history fork 会继承父 agent type。
- 根因：未遵守协作工具约束：显式指定 agent type 时，必须把 `fork_turns` 设为 `none` 或正整数，不能使用 `all`。
- 处理：改用 `fork_turns=none`，在任务消息里显式传完整文件路径、验收类型与检查项。
- 状态：open
