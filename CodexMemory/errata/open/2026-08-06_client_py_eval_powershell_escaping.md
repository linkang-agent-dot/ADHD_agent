# MR1183 Editor eval：按 Bash 方式转义双引号导致参数拆裂

- 时间：2026-08-06
- 场景：用 DebugUtils `client.py eval` 查询 `GetMeta("gift")` 等运行时类型。
- 错误：PowerShell 将 `\"` 处理后参数被拆开，client.py 报 `unrecognized arguments: gift\).GetType().FullName`。
- 原因：PowerShell 不以反斜杠作为通用引号转义；把 Bash/JSON 转义直接套进命令行会破坏 `--code` 的单参数边界。
- 绕道：PowerShell 命令层用单引号包住整段 C# 表达式，表达式内部保留普通双引号。
- 防复发：`client.py eval --code` 在 PowerShell 一律用 `--code 'C# expression with "strings"'`；不写 `\"`。

- 再犯 2026-08-13：使用反斜杠转义C#表达式中的字符串字面量，PowerShell未保留参数边界，CLI把VideoRoot拆成额外参数。

- 再犯 2026-12-02：只读代码审查的 rg 调用把多个文件放进 Bash 花括号路径，PowerShell 在执行前报语法错误。
