# Unity MCP链式eval把属性名解析成方法名

- 日期：2026-08-17
- 现象：File.ReadAllBytes(path).Length触发ArgumentException Name has invalid chars
- 根因：DebugUtils反射eval不支持方法调用后继续链式取属性，表达式被错误切步
- 处理：改用单步invoke/最简eval，复杂运行态解析用已有静态入口或隔离编译helper
- 状态：已修正

- 再犯 2026-10-30：同一输出先Select Name Length再Select Name，格式表对后组缺失Length呈1，误报5个脚本仅1字节
