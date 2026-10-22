# PowerShell foreach 语句块不能直接接输出管道

- 日期：2026-08-03
- 任务：盘点待清理的旧流程 skills
- 现象：`foreach (...) { ... } | Format-Table` 报 `An empty pipe element is not allowed`。
- 根因：PowerShell 解析器不会把裸 `foreach` 语句块直接当作可接管道的表达式。
- 处理：先用 `$rows = @(...foreach...)` 收集结果，再执行 `$rows | Format-Table`。同一轮后续命令复制统计模板时也必须沿用该结构；本次修正后曾再次误写裸 `foreach |`，说明不能只修单条命令。
- 状态：open

- 再犯（由 2026-08-06_powershell_foreach_pipeline_parse.md 合并，2026-08-11）

- 再犯（由 2026-08-07_powershell_foreach_pipe_parser.md 合并，2026-08-11）

- 再犯（由 2026-08-07_powershell_foreach_pipeline_parse_error.md 合并，2026-08-11）

- 再犯（由 2026-08-07_powershell_foreach_pipeline_parse_skin_tasks.md 合并，2026-08-11）

- 再犯（由 2026-08-10_halloween_media_status_powershell_and_errata_path.md 合并，2026-08-11）

- 再犯（由 2026-08-10_liuliu_unlock_powershell_foreach_pipeline_parse.md 合并，2026-08-11）

- 再犯（由 2026-08-10_powershell_foreach_block_cannot_pipe_directly_timeline_search.md 合并，2026-08-11）

- 再犯（由 2026-08-10_powershell_foreach_pipe_parse_remote_verify_recurred.md 合并，2026-08-11）

- 再犯（由 2026-08-10_powershell_foreach_pipe_parse_video_probe.md 合并，2026-08-11）

- 再犯（由 2026-08-10_powershell_foreach_pipeline_parse_error.md 合并，2026-08-11）

- 再犯（由 2026-08-10_powershell_foreach_pipeline_parser_error.md 合并，2026-08-11）

- 再犯（由 2026-08-10_powershell_pipeline_after_foreach.md 合并，2026-08-11）

- 再犯（由 2026-08-11_powershell_foreach_pipeline_parse.md 合并，2026-08-11）

- 再犯 2026-08-11：最终生成物检查中把foreach(...) {...}直接接到Format-Table，PowerShell报empty pipe element。

- 再犯 2026-08-12：配置bytes哈希比对脚本在foreach块后直接| Format-Table，ParserError empty pipe element。

- 再犯 2026-08-12：解析多组Unity GUID路径时把 foreach{} 直接接 Format-Table，触发 An empty pipe element is not allowed

- 再犯（由 2026-08-12_柳柳资源审计_PowerShell_空管道语法错误.md 合并，2026-08-12）

- 再犯 2026-08-13：统计媒体协议文件行数时，将 foreach 语句块直接接到 Format-Table 管道导致 ParserError: An empty pipe element is not allowed。

- 再犯 2026-08-13：盘点仓库目录时在 foreach 语句块内把 Get-ChildItem 结果直接接到管道，被 PreToolUse 拦截。

- 再犯 2026-08-14：在 foreach 语句块结束后直接接 Format-Table 管道，PowerShell 报 An empty pipe element is not allowed。

- 再犯 2026-08-16：foreach语句块后直接接Format-Table触发An empty pipe element is not allowed

- 再犯 2026-08-19：检查会话截图存在性时把 foreach 语句块直接接 Format-Table，触发 empty pipe element

- 再犯 2026-08-20：开工路径检查把 foreach 语句块直接接 Format-Table，触发 empty pipe element

- 再犯 2026-08-20：时间戳核算命令在 foreach 语句块后直接接 Format-Table，ParserError: empty pipe element。

- 再犯 2026-08-20：日志汇总命令把 foreach(...){} 直接接到 Format-Table，PowerShell 报 An empty pipe element is not allowed。

- 再犯 2026-08-20：循环构造 [$i:v] 被 PowerShell 解析为空标签，ffmpeg 报 Bad empty label。

- 再犯 2026-08-21：在 foreach(...) {...} 后直接接管道 Format-Table，PowerShell 报 An empty pipe element is not allowed。

- 再犯 2026-08-21：刚记录同一坑后再次在 foreach 语句后直接接管道，仍报 An empty pipe element is not allowed。

- 再犯 2026-08-24：验证多个Unity包候选路径时在 foreach{} 结束后直接接 Format-Table，报 An empty pipe element is not allowed。

- 再犯 2026-08-24：在 foreach($p in ...){...} 后直接接 | Format-Table，PowerShell ParserError: An empty pipe element is not allowed

- 再犯 2026-08-26：在foreach语句块闭合后直接接| Format-List，PowerShell报An empty pipe element is not allowed。

- 再犯 2026-08-26：路径存在性检查把 foreach(...){} 直接接到 Format-Table，PowerShell 报 Empty pipe element。

- 再犯 2026-08-26：统计ProtoGen文件数时foreach语句块后直接接Format-Table，ParserError empty pipe element

- 再犯 2026-08-26：分支审计命令在foreach块后直接接Format-Table并报An empty pipe element is not allowed

- 再犯 2026-08-26：检查凌霜卡图尺寸时把 foreach{} 直接接 Format-Table，触发 empty pipe element

- 再犯 2026-08-26：会话开工路径检查将 foreach 语句块直接接 Format-Table，触发 empty pipe element

- 再犯 2026-08-26：路径预检命令把 foreach 语句块直接接到 Format-Table，触发 Empty pipe element ParserError

- 再犯 2026-08-27：在foreach代码块结束后直接接Format-Table触发An empty pipe element is not allowed。
