# media-worker 与 full-history fork 参数冲突

- 时间：2026-08-07
- 任务：纪念卡动态视频异步派发。
- 现象：`spawn_agent` 同时指定 `agent_type=media-worker` 与 `fork_turns=all` 被拒绝。
- 根因：全历史 fork 会继承父 agent 类型，不能再覆盖 agent_type。
- 处理：媒体 worker 按技能协议只依赖 task json，改用 `fork_turns=none` + `agent_type=media-worker`，prompt 只传 task_id 与 skill_root。
- 状态：open
