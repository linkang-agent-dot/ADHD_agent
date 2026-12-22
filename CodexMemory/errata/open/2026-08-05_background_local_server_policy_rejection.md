# 后台本地验证服务被策略拦截

- 日期：2026-08-05
- 任务：验证 X3 节日外显内容排期合并页的离线自包含与浏览器渲染
- 现象：尝试用 PowerShell `Start-Process` 在临时隔离目录后台启动 `python -m http.server` 时，命令被执行策略拒绝。
- 根因：当前命令策略不接受该后台进程启动组合；不是 HTML 或 Python 服务本身报错。
- 处理：改为先建立隔离副本，再用受控的前台长任务启动临时 HTTP 服务，并在浏览器验收后终止服务。
- 状态：open

- 再犯（由 2026-08-05_local_preview_server_composite_command_blocked.md 合并，2026-08-11）

- 再犯（由 2026-08-11_background_python_http_server_empty_reply.md 合并，2026-08-11）

- 再犯（由 2026-08-11_local_http_start_process_policy_block.md 合并，2026-08-11）

- 再犯（由 2026-08-11_python_http_server_closed_stdout.md 合并，2026-08-11）

- 再犯（由 2026-08-11_start_process_local_http_policy_block.md 合并，2026-08-11）

- 再犯 2026-08-13：把后台启动与HTTP探活写进同一条复合 PowerShell 命令，被执行策略在启动前拒绝

- 再犯 2026-08-13：http.server 进程启动成功但最终 HTML 返回 404，说明目标目录参数未按预期传入或端口命中旧服务

- 再犯 2026-10-29：PowerShell 中的 python -c 验证脚本因嵌套引号被截断，出现 unterminated string literal

- 再犯 2026-11-06：发布和浏览器验证均成功，收口命令附带Start-Process外部URL被策略拒绝，整条命令未执行。
