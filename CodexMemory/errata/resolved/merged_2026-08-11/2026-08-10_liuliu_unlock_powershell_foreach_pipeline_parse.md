# 柳柳解锁图：PowerShell foreach 后直接管道解析失败

- 日期：2026-08-10
- 任务：核验三张解锁首帧的 task 状态与落盘路径。
- 现象：`foreach (...) { ... } | Format-Table` 抛出 `An empty pipe element is not allowed`。
- 根因：PowerShell 语句块形式的 `foreach` 不能在当前写法中直接接管道。
- 处理：先将循环结果收集到数组变量，再单独把数组传给 `Format-Table`。
- 状态：open

## 复发

- 2026-08-10 柳柳零散资源规格核对时再次写成 `foreach {...} | Format-Table`，同样解析失败。
- 后续固定模板：`$rows=@(); foreach(...) { $rows += [pscustomobject]@{...} }; $rows | Format-Table`，不再现场手写另一种形式。

- 再犯 2026-09-01：筛选历史视频 task 时 foreach (...) {...} | Format-List 报 An empty pipe element is not allowed
