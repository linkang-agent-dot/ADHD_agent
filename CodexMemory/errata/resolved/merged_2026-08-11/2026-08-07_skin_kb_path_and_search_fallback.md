# 皮肤案知识库路径与搜索工具回退

- 日期：2026-08-07
- 任务：复核 X3 9/10 月皮肤品质优化案知识库。
- 现象：先按会话薄壳中的 `.Codex\projects\...\memory` 路径读取，实际共享 memory 位于 `.claude\projects\...\memory`；随后误读 `errata\open\README.md`，实际 README 在 `errata\README.md`；本机后续调用 `rg` 又不在 PATH。
- 根因：没有先验证共享 memory 与 errata README 的实际路径，也假定同一会话内 `rg` 始终可用。
- 处理：改读 CLAUDE.md 真源给出的 `.claude` 路径；README 改读 errata 根目录；搜索回退到 `Get-ChildItem | Select-String`。后续先 `Test-Path`/`Get-Command rg` 再批量读取或搜索。
- 状态：open
