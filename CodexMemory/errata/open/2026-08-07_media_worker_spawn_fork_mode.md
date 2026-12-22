# media-worker 派发 fork 模式错误

- 日期：2026-08-07
- 任务：派发凌霜女仆俱乐部进场视频
- 现象：首次以 `agent_type=media-worker` 且 `fork_turns=all` 派发，被工具拒绝。
- 根因：指定 agent type 时不能使用全历史 fork；媒体 worker 只需 task JSON 与两行入口参数。
- 处理：改用 `fork_turns=none` 后成功派发。后续 media-worker 固定用 none。
- 状态：open


- 再犯（由 2026-08-07_media_worker_spawn_full_history_incompatible.md 合并，2026-08-11）

- 再犯（由 2026-08-10_media_worker_spawn_full_history_conflict.md 合并，2026-08-11）
