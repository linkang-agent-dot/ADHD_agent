# X3 另一 SID 运行时会锁住公共 GameServer/bin

- 日期：2026-08-11
- 任务：纪念卡升级本地 3080 功能联调
- 现象：`x3_redeploy.ps1 -Sid 3080 -ForceBuild` 停掉 3080 后，GameServer.Hotfix 仍报 MSB3021/MSB3027，DLL 被 GameServer PID 72588 锁定。
- 根因：PID 72588 是同工程的本地服 3090；不同 SID 共用 `GameServer/bin/Debug/net8.0`，脚本只停目标 SID，项目引用重编仍会写公共依赖。
- 处理：不擅停 3090；本轮 schema 未变，改用 `BuildProjectReferences=false` 只编译 Hotfix，再起 3080。后续全量重编前先枚举同工程全部 SID。
- 状态：已修正
