# PowerShell foreach 结果直接接管道解析失败

- 时间：2026-08-07
- 任务：查询三个 x3-media 视频任务状态。
- 现象：`foreach (...) { ... } | ConvertTo-Json` 报空管道元素。
- 根因：PowerShell 语句级 `foreach` 不能在该写法下直接作为管道左值。
- 处理：先用 `$rows = foreach (...) { ... }` 收集对象，再 `$rows | ConvertTo-Json`。
- 复发：同轮稍后统计 CSS 正则命中数时又写成 `foreach {...} | Format-Table`，说明该规则未落实；后续凡语句级 foreach 一律先赋给 `$rows`，不得现场直连管道。
- 状态：open

- 再犯 2026-08-27：读取礼包manifest时在foreach块内把对象直接接ConvertTo-Json管道，PreToolUse lint拦截
