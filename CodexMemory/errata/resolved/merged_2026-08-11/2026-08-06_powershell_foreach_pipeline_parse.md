# PowerShell foreach 语句直接接管道导致解析失败

- 时间：2026-08-06
- 场景：顺序查询多条 ChainPack 配置并汇总成表。
- 现象：`foreach (...) { ... } | Format-Table` 报 `An empty pipe element is not allowed`。
- 原因：把 PowerShell 语言级 `foreach` 语句直接接到了管道。
- 修正：用 `$rows = foreach (...) { ... }` 收集结果，再执行 `$rows | Format-Table`。
- 教训：需要管道处理 `foreach` 输出时，先赋值或用子表达式包裹，避免语法歧义。
