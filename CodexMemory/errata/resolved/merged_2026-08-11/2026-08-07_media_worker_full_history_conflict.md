# Media worker 与 full-history fork 参数冲突

- 日期：2026-08-07
- 场景：按 x3-media 协议派发 `media-worker` 生成纪念卡回忆剧情图。
- 现象：`spawn_agent` 同时传 `agent_type=media-worker` 与 `fork_turns=all`，工具拒绝并提示专用 agent 不能使用 full-history fork。
- 原因：显式角色覆盖只允许 `fork_turns=none` 或有限轮次；媒体任务本就以 task JSON 为单一事实源。
- 修正：专用 `media-worker` 固定使用 `fork_turns=none`，prompt 只传 TASK_ID 与 SKILL_ROOT。
- 防复发：以后派发任何专用 agent 时，先确认其是否要求无上下文 fork；x3-media 一律 `media-worker + fork_turns=none`。

- 再犯 2026-08-12：创建 x3-media worker 时同时传 agent_type=media-worker 与 fork_turns=all，被协作工具拒绝。
