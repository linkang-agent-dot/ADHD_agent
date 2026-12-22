# PowerShell foreach 后直接管道导致解析错误

- 日期：2026-08-10
- 任务：并行媒体任务状态汇总
- 现象：在 `foreach (...) { ... } | Format-Table` 结构中直接将 foreach 语句接入管道，PowerShell 报 `An empty pipe element is not allowed`。
- 根因：未先把 foreach 的输出包成数组或子表达式，语句块后的管道被解析为非法空管道元素。
- 处理：先用 `$rows = foreach (...) { ... }` 收集结果，再执行 `$rows | Format-Table`；以后多任务汇总沿用该写法。
- 复发：同日做凌霜/柳柳视频文件核对时再次写成 `foreach { ... } | Format-List`。说明仅记录写法还不够；今后凡需格式化 foreach 输出，命令起草阶段就先声明任务专用 `$...Rows` 变量，禁止事后补管道。
- 复发：同日查询 UI-07 / UI-09 任务状态时再次把 `foreach(...) { ... } | Format-Table` 写在同一语句，触发 `An empty pipe element is not allowed`。已停止复用该写法；后续固定先赋值 `$taskStatusRows = foreach(...) { ... }`，下一句再格式化。
- 状态：open，待定期复核。

- 再犯 2026-08-25：统计技能文档行数时，if/else 块后直接接 | Format-Table，PowerShell 报 An empty pipe element is not allowed。
