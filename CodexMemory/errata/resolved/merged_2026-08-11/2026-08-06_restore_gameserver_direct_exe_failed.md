# MR1183：按子进程 exe 直接恢复 GameServer 未起监听

- 时间：2026-08-06
- 场景：MR 隔离 GameServer 启动失败后，尝试按原 `GameServer.exe` 路径与参数恢复 3080。
- 错误：恢复进程 90 秒内仍未监听 26080，且直启隐藏窗口没有 stdout/stderr 证据。
- 原因假设：原现场虽显示 `GameServer.exe` 子进程，但标准启动入口是 `dotnet run --project GameServer --no-build -- ...`；只复刻子进程命令不等于复刻启动器环境。
- 绕道：核验并停止失败 PID 后，用原始 `dotnet run --project GameServer --no-build --` 入口在 `server` 工作目录启动，同时重定向 stdout/stderr 到独立文件并轮询进程+端口。
- 防复发：恢复托管服务必须复刻顶层启动命令，不从监听进程的子进程命令行反推；首次启动就捕获 stdout/stderr。
