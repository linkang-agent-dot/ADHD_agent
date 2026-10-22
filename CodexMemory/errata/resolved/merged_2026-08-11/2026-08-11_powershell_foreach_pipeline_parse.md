# PowerShell foreach 直接接管道解析失败

- 日期：2026-08-11
- 任务：查询三套 UI 拆图任务状态
- 现象：写成 `foreach (...) { ... } | Format-Table` 时 PowerShell 报 `An empty pipe element is not allowed`。
- 根因：`foreach` 语言结构的输出没有先包成可管道化的表达式，直接在闭合花括号后接管道在当前解析器中无效。
- 处理：改为 `$rows = foreach (...) { ... }; $rows | Format-Table`，或使用 `@(foreach(...){...}) | Format-Table`。
- 再犯：同日检查 HTML 资源引用时再次在 `foreach {...}` 后直接接 `| Format-Table`；固定使用 `$rows = foreach (...) {...}` 两句式，不再现场缩写。
- 状态：已修正
