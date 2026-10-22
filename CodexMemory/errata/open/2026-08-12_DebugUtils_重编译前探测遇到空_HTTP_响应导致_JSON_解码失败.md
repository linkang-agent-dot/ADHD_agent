# DebugUtils 重编译前探测遇到空 HTTP 响应导致 JSON 解码失败

- 日期：2026-08-12
- 现象：editors 刚成功，随后 recompile 在 discover_editors 的 ping 阶段收到空响应并 JSONDecodeError。
- 根因：Prefab 刷新触发 Unity 短暂 reload/HTTP 桥不稳定窗口，客户端未对空响应做重试。
- 处理：先轮询 ping 恢复，再重新触发一次 recompile；不把桥空响应当作编译失败。
- 状态：已修正

- 再犯（由 2026-08-12_Unity_recompile重载期返回空HTTP响应.md 合并，2026-08-12）

- 再犯 2026-08-19：同时并行查询 PlayerID 和 ServerID，违反 DebugUtils 不并行 Unity HTTP 请求的规则

- 再犯 2026-08-20：MCP ping 刚成功后 eval EditorApplication.isPlaying 返回空响应导致 JSONDecodeError

- 再犯 2026-08-26：editor_reload.py start 调 resolve_editor_port 时，HTTP 200 空响应被 json.loads 解析为 JSONDecodeError，命令 exit 1

- 再犯 2026-08-26：重编译结束前发出的ping在桥恢复窗口拿到空HTTP响应，client.py解析JSON失败
