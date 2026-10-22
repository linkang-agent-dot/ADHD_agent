# media-worker 与 full-history fork 参数冲突

- 日期：2026-08-10
- 场景：并行启动纪念卡三条动态视频生成。
- 现象：`spawn_agent` 同时指定 `agent_type=media-worker` 与 `fork_turns=all`，工具拒绝执行。
- 原因：完整历史 fork 会继承父 agent 类型，不能同时覆盖为 media-worker。
- 修正：专用 worker 使用 `fork_turns=none`，并仅传递 skill 要求的 `TASK_ID` 与 `SKILL_ROOT`。
- 防复发：凡指定非 default 的 `agent_type`，默认搭配 `fork_turns=none`。
