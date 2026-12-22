# Node REPL 直接 fetch 媒体 CDN 失败

- 日期：2026-08-11
- 任务：抖音播放器 CDN 故障诊断
- 现象：在 Node REPL 中对页面已公开的视频资源执行只读 HEAD 请求时仅返回 `fetch failed`，没有 HTTP 状态或响应头。
- 根因：Node REPL 运行环境无法建立到该 CDN 的请求连接；该表面不适合承担网络层诊断。
- 处理：改用 PowerShell/curl 做 HEAD 与 TCP 分层诊断；浏览器只负责页面和播放器状态观察。
- 状态：已修正

- 再犯 2026-08-19：Node REPL代码中的模板字符串包含Markdown反引号，触发Unexpected identifier。
