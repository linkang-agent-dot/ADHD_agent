# Start-Process dotnet run 在隔离worktree仍启动主仓输出

- 日期：2026-08-28
- 现象：指定 WorkingDirectory 为 dev_festival worktree 后，Game/Map 监听进程 CommandLine 仍指向 C:\x3-project\server 输出
- 根因：dotnet run 的项目/输出解析未按预期锁定隔离目录，当前环境存在路径解析或旧 build 元数据干扰
- 处理：停掉误起进程，改为用隔离 worktree 内已编译的 GameServer.exe/MapServer.exe 绝对路径直接启动，并按端口 OwningProcess 回查
- 状态：已修正

- 再犯 2026-12-15：圣夜截击 R6 启动 Center、Game 和 Map 后，E 盘 pagefile 增长约 4 GB，盘余量瞬降至低于 3 GB
