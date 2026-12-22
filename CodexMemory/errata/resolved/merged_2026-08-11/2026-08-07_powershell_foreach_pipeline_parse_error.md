# PowerShell foreach 结果直接接管道触发解析错误

- 日期：2026-08-07
- 任务：校验 10 月万圣节三条媒体任务 JSON
- 现象：`foreach (...) { ... } | Format-Table` 在该内联命令结构下报 `An empty pipe element is not allowed`，校验未执行；任务尚未派发、未触发生成。
- 根因：把 `foreach` 语句块直接作为管道左值，PowerShell 解析器未接受当前拼接形式。
- 处理：先把循环输出收集到 `$rows=@(...)`，再单独 `$rows | Format-Table`；校验通过后才派 worker。
- 复发：同轮查询三条任务状态时再次写成 `foreach {...} | Format-Table` 并触发同一解析错误；后续内联 PowerShell 需要固定复用 `$rows=@(...)` 模板，不再临场手写管道。
- 状态：open

- 再犯 2026-08-14：校验两份媒体任务 JSON 时 foreach 语句块直接接 Format-List 导致 ParserError

- 再犯 2026-08-14：读取四个媒体 task JSON 后在 foreach 语句块末尾直接接 Format-Table，ParserError empty pipe element

- 再犯 2026-08-19：校验两个媒体任务JSON时把 foreach(){...} 直接接到 Format-Table，PowerShell报 Empty pipe element。
