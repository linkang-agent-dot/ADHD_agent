# PowerShell 子进程异步事件回调没有 Runspace

- 日期：2026-08-11
- 场景：MCP stdio helper 异步收集子进程 stderr。
- 错误：给 `ErrorDataReceived` 注册 PowerShell script block；回调在线程池线程执行时没有 Runspace，导致 PowerShell 进程未处理异常退出。
- 影响：第二次 Unity MCP 直连尝试失败。
- 修复：不在 .NET 异步事件里运行 PowerShell script block，改为主线程持有 `ReadToEndAsync()` task。
- 后续防线：PowerShell 中不要直接把 script block 挂到可能在线程池触发的 .NET 事件；用 task/polling 或显式 Runspace。
