# 指定 checker 类型时误用 full-history fork

- 日期：2026-08-10
- 任务：X3 9 月英雄品质 UI-01～UI-10 全量复核
- 现象：调用 `spawn_agent` 时同时指定 `agent_type=l1-game-ux-checker` 与 `fork_turns=all`，工具拒绝并提示全历史 fork 会继承父 agent 类型。
- 根因：未遵守协作工具约束：显式覆盖 agent 类型时必须使用 `fork_turns=none` 或有限正整数。
- 处理：验收任务描述已自包含，改用 `fork_turns=none` 重新派发。
- 状态：open
