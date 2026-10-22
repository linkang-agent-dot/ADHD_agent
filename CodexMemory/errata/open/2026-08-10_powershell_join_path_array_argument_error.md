# PowerShell Join-Path 数组参数误用

- 日期：2026-08-10
- 场景：核对纪念卡三条既有动态视频规格。
- 现象：在数组字面量内连续写多个 `Join-Path` 表达式时，逗号被解析进同一次调用，导致 `AdditionalChildPath` 收到数组并报参数类型错误。
- 原因：每个 `Join-Path` 调用未分别加括号，PowerShell 的参数绑定把后续表达式合并到了首个调用。
- 修正：对数组中的每个 `Join-Path` 表达式单独加括号，或直接使用完整字面路径。
- 防复发：凡在 `@(...)` 中排列命令表达式，逐项使用 `(Join-Path ...)`，执行前先打印 `$videos | ForEach-Object { $_ }` 核对元素数量与类型。

- 再犯 2026-08-24：ProtoGen全量哈希验证中把Join-Path  -Path，5136个文件循环重复报命令不存在
