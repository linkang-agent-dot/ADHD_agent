# MR1183 恢复启动：重定向目录不存在导致 launcher 未创建

- 时间：2026-08-06
- 场景：用 `dotnet run` 恢复 3080 GameServer 并重定向 stdout/stderr。
- 错误：重定向目标父目录 `C:\x3-project\.omx` 不存在，`Start-Process` 失败；脚本未启用 fail-fast，继续对空 `$launcher` 调 `Refresh()`，重复产生次生错误。
- 影响：本轮实际没有启动 launcher；端口仍未恢复，但也没有额外残留服务进程。
- 绕道：使用已存在的 `$env:TEMP` 作为日志目录；设置 `$ErrorActionPreference='Stop'`，启动返回为空立即终止，绝不进入轮询。
- 防复发：`Start-Process -RedirectStandard*` 前先验证父目录；所有“启动→轮询”脚本启用 fail-fast，并先断言返回的 Process 对象非空。

- 再犯 2026-11-19：Unity明确编译失败退出1且无本项目Unity进程，但本人launcher等待器持续无回执，旧成功结果滞留
