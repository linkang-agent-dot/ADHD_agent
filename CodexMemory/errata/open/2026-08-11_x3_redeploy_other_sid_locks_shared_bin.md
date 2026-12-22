# X3 另一 SID 运行时会锁住公共 GameServer/bin

- 日期：2026-08-11
- 任务：纪念卡升级本地 3080 功能联调
- 现象：`x3_redeploy.ps1 -Sid 3080 -ForceBuild` 停掉 3080 后，GameServer.Hotfix 仍报 MSB3021/MSB3027，DLL 被 GameServer PID 72588 锁定。
- 根因：PID 72588 是同工程的本地服 3090；不同 SID 共用 `GameServer/bin/Debug/net8.0`，脚本只停目标 SID，项目引用重编仍会写公共依赖。
- 处理：不擅停 3090；本轮 schema 未变，改用 `BuildProjectReferences=false` 只编译 Hotfix，再起 3080。后续全量重编前先枚举同工程全部 SID。
- 状态：已修正

- 再犯 2026-11-09：把本轮错误bin cwd下的27份Hotfix临时同步写成了通用联调必做步骤。

- 再犯 2026-11-25：产物实际在bin-r2根，先尝试net8.0子目录不存在

- 再犯 2026-12-02：旧转盘 ServerTests DLL 是 12月1日产物，筛当日新增用例无匹配但 VSTest exit 0。
