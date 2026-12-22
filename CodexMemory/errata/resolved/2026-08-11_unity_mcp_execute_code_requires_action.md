# Unity MCP execute_code 需要 action 参数

- 日期：2026-08-11
- 任务：纪念卡升级 84/85 本地功能联调
- 现象：调用 `execute_code` 只传 `code`，服务端返回 `action Missing required argument`。
- 根因：误按旧接口记忆调用，当前 Unity MCP 的 `execute_code` 参数模型要求同时提供 `action`。
- 处理：补传 `action=execute`，并把该签名纳入后续 MCP 调用检查。
- 状态：已修正

- 复核：已提炼进 LESSONS 新规则（2026-08-14 周蒸馏）
