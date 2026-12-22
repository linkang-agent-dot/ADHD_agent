# PowerShell foreach 后直接接管道导致解析错误

- 日期：2026-08-10
- 任务：x3-media worker 检查参考图片路径
- 现象：`foreach (...) { ... } | ConvertTo-Json` 报 `An empty pipe element is not allowed`。
- 根因：PowerShell 中语句级 `foreach` 不能在该写法下直接接管道。
- 处理：先将 foreach 输出赋给变量或用 `@(...)` 包裹，再传给 `ConvertTo-Json`；后续改用逐项直接输出。
- 状态：open

- 再犯 2026-08-13：将 foreach 代码块的输出直接写成 } | ConvertTo-Json 时 PowerShell ParserError: An empty pipe element is not allowed。

- 再犯 2026-08-13：只读知识库路径探测命令触发 ParserError: empty pipe element

- 再犯 2026-08-13：查询本地化行时把 foreach 语句块直接接到 ConvertTo-Json，触发 ParserError: An empty pipe element is not allowed。

- 再犯 2026-08-14：在同一行 foreach 块结束后直接接 | ConvertTo-Json，PowerShell 报 An empty pipe element is not allowed。

- 再犯 2026-08-14：批量下载返图时在foreach块后直接接ConvertTo-Json，PowerShell报An empty pipe element is not allowed

- 再犯 2026-08-14：图片台账改名后把 foreach 语句块直接接 ConvertTo-Json，触发 empty pipe element ParserError

- 再犯 2026-08-20：在 if/else 语句块结束后直接接 | ConvertTo-Json，ParserError: An empty pipe element is not allowed。

- 再犯 2026-08-24：在检查两份 X3 GUI 知识库路径时，foreach 语句块直接接 ConvertTo-Json，触发 An empty pipe element is not allowed。

- 再犯 2026-08-24：检查 X3 GUI 知识库路径时，foreach 语句块直接接 ConvertTo-Json，触发 An empty pipe element is not allowed。

- 再犯 2026-08-25：批量读取只读规则文件时，foreach 语句块内对象直接接 ConvertTo-Json 管道，被 PreToolUse LINT-GATE:ps-foreach-pipe 拦截。

- 再犯 2026-08-28：下载GRFal候选时在 foreach 语句块结束后直接接 | ConvertTo-Json，PowerShell报 An empty pipe element is not allowed

- 再犯 2026-08-28：for循环结束后直接写管道到ConvertTo-Json触发An empty pipe element is not allowed

- 再犯 2026-08-30：在一行 PowerShell 中让 foreach(...){} 直接接 | ConvertTo-Json，两次触发 ParserError: empty pipe element

- 再犯 2026-09-01：为计算Claude memory候选索引哈希时将foreach代码块直接接到ConvertTo-Json，PowerShell报Empty pipe element。
