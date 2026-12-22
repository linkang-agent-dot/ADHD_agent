# EditorDebugMCP eval嵌套调用解析失败

- 日期：2026-08-28
- 现象：用LocalizationMgr.Get(CPack.I(207201).Name)做运行时取证时，eval解析器把内层调用误判为字面量并报FormatException
- 根因：DebugUtils eval表达式解析器不支持方法参数中再嵌套方法调用
- 处理：拆成两步：先读CPack.Name得到key，再用常量key调用LocalizationMgr.Get；复杂链改invoke-chain或窄探针
- 状态：已修正

- 再犯 2026-08-28：Asset 导入成功后直接 eval LocalizationMgr.Get，MCP 报 TypeAccessException 无法解析类型
