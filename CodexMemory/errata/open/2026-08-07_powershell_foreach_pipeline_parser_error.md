# PowerShell foreach 结果直接接管道产生解析错误

- 时间：2026-08-07
- 场景：校验 HTML 中 `_assets` 引用是否全部存在。
- 错误：在命令行里把 `foreach (...) { ... } | Format-Table` 直接连接，PowerShell 报 empty pipe element。
- 影响：并行静态验证聚合失败，需要重跑三项验证。
- 正确做法：先把 foreach 输出赋给数组变量（如 `$rows = foreach (...) {...}`），再 `$rows | Format-Table`。
- 状态：open

- 再犯（由 2026-08-10_delivery_copy_not_synced_and_powershell_pipeline_parse.md 合并，2026-08-11）

- 再犯（由 2026-08-12_PowerShell循环拼client_py_eval表达式引号被错误转义.md 合并，2026-08-12）
