# PowerShell foreach 直接接管道导致解析失败

- 日期：2026-08-07
- 任务：轮询 X3 媒体任务状态
- 现象：`foreach (...) { ... } | Format-List` 在当前 PowerShell 解析为 empty pipe element，状态查询失败。
- 根因：把语言级 `foreach` 语句直接作为管道左值，未用数组/子表达式包裹。
- 修正：后续先用 `$rows = foreach (...) { ... }` 收集结果，再执行 `$rows | Format-List`；或用 `ForEach-Object` 管道。
- 状态：已记录，后续查询改用安全写法。

- 再犯 2026-08-12：比较六组资源哈希时 foreach 后直接接 Format-List，触发 empty pipe element。

- 再犯 2026-08-12：foreach 语句块后直接接 Format-List 导致 empty pipe element ParserError

- 再犯 2026-08-13：汇总三份 task JSON 时 foreach 结束后直接接 Format-List，触发 empty pipe element

- 再犯 2026-08-20：主城资源盘点命令在 foreach 结束后直接接 Format-List，ParserError empty pipe element

- 再犯 2026-08-20：文件哈希检查命令在foreach结束后直接接Format-List报空管道元素

- 再犯 2026-08-27：读取失败记录时foreach闭合后直接管道Format-List触发empty pipe parser error

- 再犯 2026-10-29：DingTalk缓存统计时再次在foreach体真闭合后直接接Format-List，解析失败

- 再犯 2026-10-29：抽P2任务配置时在 for {...} 后直接接 Format-List，PowerShell 报管道元素为空。
