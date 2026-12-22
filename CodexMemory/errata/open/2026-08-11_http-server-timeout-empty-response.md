# 前台 http.server 超时后端口仍占用但返回空响应

- 日期：2026-08-11
- 任务：为本地自包含 HTML 批量生成景点卡截图
- 现象：启动 `python -m http.server` 的 shell cell 到达 timeout 后，Python 进程仍监听端口，但浏览器与 `Invoke-WebRequest` 均得到 `ERR_EMPTY_RESPONSE`。
- 根因：父 shell/cell 已结束，子 Python 进程残留且标准输出管道失效；请求处理日志写入断开的管道时，连接被提前中断。
- 处理：用 `Get-NetTCPConnection` 定位监听 PID，核验进程路径确为本轮启动的 Python 后停止；随后以更长 timeout 重新启动前台服务，并保留 cell id 在任务结束时显式终止。
- 状态：已修正


- 再犯 2026-08-19：明知全量导表约需两分钟，仍以1秒timeout启动，进程被工具终止

- 再犯 2026-11-21：补丁生成断言失败，但后续日报仍以旧184包启动；CtrlC结束shell后Python子进程仍在
