# PowerShell函数转发git短参数-p发生公共参数歧义

- 日期：2026-08-26
- 现象：调用封装函数Invoke-Git commit-tree ... -p ...时报Parameter name p is ambiguous。
- 根因：PowerShell先把-p解析为函数的公共参数缩写，而不是ValueFromRemainingArguments中的Git参数。
- 处理：向封装函数传Git短参数时统一用-InArgs/显式字符串数组，禁止把-p/-m作为裸函数参数。
- 状态：已修正
