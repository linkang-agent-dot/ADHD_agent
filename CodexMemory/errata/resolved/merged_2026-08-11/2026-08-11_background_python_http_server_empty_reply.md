# 后台 Python http.server 返回空响应

- 日期：2026-08-11
- 任务：对本地抖音素材雷达 HTML 做真实手机视口验收
- 现象：用 `Start-Process python -m http.server` 启动后进程仍在、TCP 可连接，但 `Invoke-WebRequest` 报 `ResponseEnded`，`curl` 报 `Empty reply from server`；重定向 stdout/stderr 后日志仍为空。
- 根因：尚未完全定位；同时确认本机 `python` 启动入口会产生实际解释器子进程，`Start-Process` 返回的 launcher PID 不是最终服务 PID，按返回 PID 停止可能遗留子进程。
- 处理：通过 `Win32_Process.CommandLine` 精确识别并停止实际 `http.server 8765` 进程；本轮不继续用该服务做验收，也未触碰其他 Python 进程。
- 状态：open

- 再犯 2026-11-24：三端编译均exit0，但maintenance start调用不存在的server/Tools/launch_local_process.py，尚未启动任何服务
