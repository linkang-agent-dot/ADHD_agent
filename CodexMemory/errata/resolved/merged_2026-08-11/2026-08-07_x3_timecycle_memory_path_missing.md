# AGENTS 指定的 X3 TimeCycle memory 路径不存在

- 时间：2026-08-07
- 场景：按 X3 触发规则读取 `C:\Users\linkang\.Codex\projects\C--Users-linkang\memory\reference_x3_timecycle.md`。
- 现象：PowerShell `Get-Content` 报路径不存在；同时把多个长文件合并读取导致输出截断。
- 修正：先定位当前实际 memory 根目录，再单独读取目标文件；长 SKILL/档案按行数分段读到 EOF。
- 教训：知识库路径可能因 `.Codex`/`.claude` 迁移变化，固定路径失效时先搜索同名文件；不要在同一次输出中拼接多个长文件。

- 再犯 2026-08-27：Get-Content Editor.log | Select-Object -Skip 397690读取40万行日志时Insufficient memory

- 再犯 2026-11-04：git ls-files列出AGENTS.md后直接Get-Content，稀疏WT未检出导致找不到路径

- 再犯 2026-11-05：首批Test-Path已显示x3-config-review/mr不在.agents，后续又Get-Content同路径失败。
