# media-worker 指定类型与完整历史继承不兼容

- 日期：2026-08-07
- 任务：派发凌霜至尊互动二层 v5 视频
- 现象：`spawn_agent` 同时使用 `agent_type=media-worker` 与 `fork_turns=all` 被运行时拒绝，提示完整历史派生会继承父 agent 类型。
- 根因：自定义 agent 类型只能在不继承完整历史的派生方式下显式指定。
- 处理：改用 `fork_turns=none`，所有任务上下文由 task JSON 提供，随后成功派发且未重复提交生成。
- 状态：open
