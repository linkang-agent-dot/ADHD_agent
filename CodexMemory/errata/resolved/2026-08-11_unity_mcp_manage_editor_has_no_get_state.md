# Unity MCP manage_editor 没有 get_state 动作

- 日期：2026-08-11
- 任务：纪念卡升级 MCP 运行时验证
- 现象：`manage_editor action=get_state` 返回 literal validation error。
- 根因：当前工具只支持 play/pause/stop 等动作，不提供读取状态动作。
- 处理：读取状态改用 `execute_code` 查询 `EditorApplication.isPlaying/isCompiling`，状态变更继续用 `manage_editor`。
- 状态：已修正

- 复核：已提炼进 LESSONS 新规则（2026-08-14 周蒸馏）

- 再犯 2026-08-31：为立即补调试入口时在Play状态修改C#，随后editor_reload stop返回EditorNotFound
