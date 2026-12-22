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

- 再犯 2026-08-27：用 for(...){} 结果直接接 Format-Table，触发 An empty pipe element is not allowed。

- 再犯 2026-08-28：foreach 双重循环后直接接 Format-Table 导致 Empty pipe element

- 再犯 2026-08-28：worktree目录检查时再次把 foreach 直接接 Out-String，触发 Empty pipe element

- 再犯 2026-08-28：用 foreach 语句块直接接 Format-Table，触发 An empty pipe element is not allowed

- 再犯 2026-08-28：检查 Unity MCP client.py 候选路径时，把 foreach 语句块直接接到 Format-Table，触发空管道解析错误。

- 再犯 2026-08-28：日志定位命令在 foreach 块内组合管道，被 ps-foreach-pipe PreToolUse gate 拦截

- 再犯 2026-08-28：会话开工路径检查时 foreach 语句块后直接接 Format-Table，触发 Empty pipe element

- 再犯 2026-08-28：统计skill文档行数时把foreach语句块直接接到Format-Table管道，触发An empty pipe element is not allowed。

- 再犯 2026-08-28：foreach(...){} 后直接接 Format-Table，ParserError empty pipe element

- 再犯 2026-08-28：文件存在性检查命令报 An empty pipe element is not allowed

- 再犯 2026-08-28：检查两份媒体任务状态时把 foreach 语句块直接接 Format-Table，ParserError empty pipe element。

- 再犯 2026-08-28：foreach/for 控制块后直接写 | Format-Table，多次触发 An empty pipe element is not allowed

- 再犯 2026-08-31：路径探测命令在 foreach 语句块后直接接 Format-Table 管道，报 An empty pipe element is not allowed

- 再犯 2026-08-31：在 foreach 中把 [pscustomobject]@{...} 直接接 Format-Table，报 An empty pipe element is not allowed，整段备份与替换未执行

- 再犯 2026-08-31：静态校验命令报 An empty pipe element is not allowed

- 再犯 2026-08-31：GitLab MR 查询脚本 foreach 使用 $pid 导致只读变量覆盖报错

- 再犯 2026-08-31：解析尼罗ActvOnline行时在foreach语句块后直接接Format-Table，触发empty pipe element

- 再犯 2026-09-01：for循环结束后直接接 Format-Table，报 An empty pipe element is not allowed

- 再犯 2026-09-01：覆盖前哈希审计命令把 foreach 语句块直接接 Format-Table，触发 empty pipe element ParserError

- 再犯 2026-09-01：查询 3080 监听端口时把 foreach 语句块直接接 Format-Table，触发 An empty pipe element is not allowed。

- 再犯 2026-09-01：枚举候选 bytes 后直接接 Format-Table，报 An empty pipe element is not allowed

- 再犯 2026-09-01：路径预检命令出现 An empty pipe element is not allowed

- 再犯 2026-09-01：在foreach结束花括号后直接接Format-List，触发An empty pipe element is not allowed

- 再犯 2026-09-05：只读 worktree 盘点命令在构造 C 盘目录表时出现 An empty pipe element is not allowed，整条命令未执行。

- 再犯 2026-09-06：foreach worktree 循环体内把 Get-ChildItem 管道收集到数组被旧正则误判

- 再犯 2026-09-09：用内嵌 if/三元式构造 pscustomobject 后直接接管道时出现 An empty pipe element is not allowed

- 再犯 2026-09-10：开工路径检查命令在 foreach 语句块后直接接 Format-Table，触发 ParserError empty pipe element

- 再犯 2026-09-14：worktree远端核对命令在foreach体内使用嵌套管道时被ps-foreach-pipe闸门拦截，命令未执行

- 再犯 2026-09-18：每日 worktree 清理的只读最近写入扫描命令未执行，PreToolUse 把 foreach 体内的合法管道误判为 foreach 后直接接管道。

- 再犯 2026-09-18：只读探测 Claude 配置路径时，foreach 语句块后直接接 Format-Table，PowerShell 报 empty pipe element。
