# media-worker 派发时误用 full-history fork

- 日期：2026-08-10
- 场景：按 x3-media 派发 `media-worker` 任务 `20260810-111609-59a9`。
- 错误：同时指定 `agent_type=media-worker` 与 `fork_turns=all`，运行时拒绝：full-history fork 会继承父 agent type。
- 影响：worker 未启动；task JSON 仍为 `pending`，没有产生后端调用或重复消耗。
- 修正：媒体 worker 不需要主对话全文，改用 `fork_turns=none`，上下文全部从 task JSON 与 SKILL_ROOT 读取。
