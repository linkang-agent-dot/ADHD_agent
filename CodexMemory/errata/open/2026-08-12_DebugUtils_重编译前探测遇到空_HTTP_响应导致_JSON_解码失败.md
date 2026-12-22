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

- 再犯 2026-08-31：触发 recompile 时 client.py 在 discover_editors 的 /ping 读取到空响应，json.loads 抛 JSONDecodeError。

- 再犯 2026-11-20：SS前20逐款JSON有原图视频和引用闭包证据，但缺has_dynamic与直接原prefab路径SHA字段

- 再犯 2026-11-20：域重载期间/invoke返回空体，轮询json.loads抛JSONDecodeError中断

- 再犯 2026-11-26：R16精确还原时官方recompile入口超时exit1，Bee实际持续构建，随后桥JSON/HTTP暂不可用

- 再犯 2026-12-01：R3 首编 CS0117，补挂两份精确提交依赖后异步刷新请求超时，但 Unity 日志证明请求已执行。
