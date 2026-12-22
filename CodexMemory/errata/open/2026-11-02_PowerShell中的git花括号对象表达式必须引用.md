# PowerShell中的git花括号对象表达式必须引用

- 日期：2026-11-02
- 现象：git rev-parse的SHA^{tree}未加引号，被PowerShell拆成-encodedCommand，返回ambiguous argument；不影响随后独立push。
- 根因：Git revision表达式含花括号，PowerShell将其当脚本块处理。
- 处理：改为单引号包住完整SHA^{tree}与HEAD^{tree}，核验两者tree完全相同。
- 状态：已修正

- 再犯 2026-11-02：rev-parse HEAD^{tree}未引号被PowerShell当ScriptBlock并拒绝，未取得树号

- 再犯 2026-11-03：核对FETCH_HEAD^{tree}时PowerShell将花括号解析成ScriptBlock而非git参数。

- 再犯 2026-11-17：git blame -L函数正则参数在PowerShell拆开，报bad revision

- 再犯 2026-11-25：git rev-parse HEAD^{tree}在PowerShell报ScriptBlock参数错误
