# PowerShell 使用只读 PID 变量导致轮询失败

- 日期：2026-08-20
- 现象：Unity 登录轮询把客户端 PlayerID 结果写入变量 pid，触发 Cannot overwrite variable PID
- 根因：PowerShell 变量名大小写不敏感，pid 命中内置只读变量 PID
- 处理：改用 playerIdJson 等任务专用变量名；MCP 重载空响应按探活窗口处理
- 状态：已修正

- 再犯 2026-08-21：给 overwrite variable PID。

- 再犯 2026-09-01：foreach 校验 MR 时赋值 $pid 报 Cannot overwrite variable PID，随后沿用系统进程号 233952 请求项目导致 404

- 再犯 2026-09-01：Pack映射脚本报Cannot overwrite variable PID，PackRows为0
