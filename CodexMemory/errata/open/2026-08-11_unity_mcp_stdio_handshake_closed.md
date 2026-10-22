# Unity MCP stdio 握手关闭

- 日期：2026-08-11
- 任务：纪念卡 HTML→Prefab 正式落地
- 现象：`list_mcp_resources(server=unityMCP)` 报 `MCP startup failed: handshaking ... connection closed: initialize response`；同一启动命令手工运行可启动 FastMCP 3.4.7 并识别 Unity 工具域。
- 根因：待确认；当前证据表明包和 Unity Editor 都存在，问题发生在 Codex stdio initialize 阶段，手工启动时 stdout 会打印 FastMCP banner/INFO，可能污染协议流。
- 处理：检查 mcp-for-unity/FastMCP 的 banner 与 stdio 配置，修复握手后再执行 batch；不绕过 Skill 直接改 Prefab YAML。
- 后续：HTTP transport 可成功 initialize，但首版 `mcp_http_call.ps1` 在发送 initialized 通知时得到 `Session not found`；需要核对 PowerShell 对 `Mcp-Session-Id` 响应头的取值，避免把字符串错误截成首字符。
- 状态：open
