# MR1183 隔离 GameServer 启动未监听 26080

- 时间：2026-08-06
- 场景：停止主仓 3080 GameServer 后，从 `C:\x3-wt-mr1183` 启动已编译的 MR GameServer。
- 错误：进程启动后 60 秒内没有监听 telnet 端口 26080，命令报 `MR GameServer did not listen on 26080`。
- 影响：3080 的 Map/Center 与数据库未动，但 GameServer 暂时不可用；必须先取新进程日志，再恢复旧 GameServer 或修正明确的启动缺口。
- 处理纪律：核验 PID/可执行路径后停止失败的新进程，按原路径与原参数恢复主仓 GameServer；不在未知状态下继续购买测试。
- 防复发：隔离 worktree 首次启动除 build 成功外，还要预检运行时 Resource/Domain/HotFix 依赖及工作目录；启动等待同时 tail 独立日志，不只盯端口。

- 再犯（由 2026-08-06_restore_gameserver_direct_exe_failed.md 合并，2026-08-11）
