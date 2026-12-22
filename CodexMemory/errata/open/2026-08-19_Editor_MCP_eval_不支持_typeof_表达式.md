# Editor MCP eval 不支持 typeof 表达式

- 日期：2026-08-19
- 现象：使用 Object.FindObjectsOfType(typeof(UI.UIActvVoyage), true) 时 ExpressionParser 报无法解析 typeof
- 根因：把标准 C# typeof 语法直接交给了只支持简化表达式的 Editor MCP eval 解析器
- 处理：复杂类型查找落成 C# 静态调试方法后 invoke，或用 invoke/instanceID 链路，不再在 eval 中使用 typeof
- 状态：已修正

- 再犯 2026-09-03：调用 Resources.FindObjectsOfTypeAll(typeof(GameObject)) 时 ExpressionParser 报 FormatException

- 再犯 2026-11-02：client.py eval使用new object[]花括号批量取值，ExpressionParser报无法识别字符。
