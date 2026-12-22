# PowerShell foreach 语句块直接接管道再次解析失败

- 日期：2026-08-07
- 任务：查询 x3-media 两个后台任务状态。
- 现象：`foreach (...) { ... } | Format-Table` 报 `An empty pipe element is not allowed`。
- 根因：当前 PowerShell 解析器不接受该语句块直接进入后续管道。
- 处理：先把 foreach 输出收集进数组变量，再单独送入 `Format-Table`。
- 复发：同日查询三项媒体任务时再次写成 `foreach {...} | Format-Table` 并触发同一错误；已立即改为 `$rows=@(); foreach {...; $rows += ...}; $rows | Format-Table`。后续状态查询固定使用数组收集写法。
- 状态：open

- 再犯 2026-09-01：统计x3-media指令文件行数时，foreach块后直接接Format-Table导致ParserError empty pipe element
