# MR1183 配方检索：PowerShell 双引号破坏 rg 正则

- 时间：2026-08-06
- 场景：搜索 X3 配方中的资源读取和礼包购买表达式。
- 错误：包含 `GetMeta("storage")` 的正则经过 PowerShell 双引号解析后变成未闭合分组，`rg` 报 `regex parse error: unclosed group`。
- 原因：在 PowerShell 命令字符串中混用反斜杠与双引号，错误地按 Bash 转义思路构造正则。
- 绕道：对已知字面量使用 `rg -F -e 'pattern1' -e 'pattern2'`，PowerShell 外层/内层均用单引号；复杂正则拆成独立调用。
- 防复发：PowerShell 下含括号/引号的代码搜索默认走 `rg -F`，确需正则再单独验证 pattern。
