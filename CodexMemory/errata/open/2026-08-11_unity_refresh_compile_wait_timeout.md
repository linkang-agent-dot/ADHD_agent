# Unity MCP refresh_unity 等待编译超过服务端 30 秒

- 日期：2026-08-11
- 场景：纪念卡 UI 代码写入后请求 Unity 强制刷新、编译并等待 ready。
- 错误：客户端给了 180 秒，但 Unity MCP 命令处理固定在 30000ms 超时，返回 `Command processing timed out after 30000 ms`。
- 影响：无法由该调用判断编译成功或失败；刷新/编译请求可能已经触发。
- 后续：改为 `wait_for_ready=false` 发起刷新，再用 `read_console` 与 editor state 独立轮询结果，不能把命令超时当编译失败。
