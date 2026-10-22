# PowerShell foreach 结果直接接管道的解析错误

- 日期：2026-08-10
- 场景：轮询三条 x3-media 任务状态。
- 现象：`foreach (...) { ... } | Format-Table` 报 `An empty pipe element is not allowed`。
- 原因：当前 PowerShell 解析上下文不接受语句级 `foreach` 后直接接管道。
- 修正：先写 `$rows = foreach (...) { ... }`，再执行 `$rows | Format-Table`。
- 防复发：需要格式化循环输出时，统一先收集到变量再接管道。
