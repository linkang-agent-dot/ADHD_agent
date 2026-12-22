# UseAppHost=false构建后用dotnet dll重启而非旧exe

- 日期：2026-11-24
- 现象：GameServer完整编译0错，按基线exe命令启动WinError2
- 根因：UseAppHost=false生成dll并移除了旧apphost，不能复用exe入口
- 处理：核GameServer.dll实际存在，使用dotnet GameServer.dll加原参数与原cwd后台启动；还原时恢复备份原exe及原命令
- 状态：已修正
