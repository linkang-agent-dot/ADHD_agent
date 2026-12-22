# python -c 字面量换行转义导致 SyntaxError

- 日期：2026-08-11
- 任务：动态纪念卡视频首尾帧差异验收
- 现象：在 PowerShell 中给 `python -c` 传入包含字面量 `\n` 的多行循环代码，Python 将反斜杠视为非法续行字符并报 `SyntaxError: unexpected character after line continuation character`。
- 根因：把适合脚本文件的多行结构硬塞进 `python -c`，且误以为 PowerShell 会把 `\n` 转成真实换行。
- 处理：改用单行可表达的读取逻辑，或调用已有脚本；复杂多行诊断不再用 `python -c` 字面量 `\n` 拼接。
- 状态：已修正

- 复核：LESSONS 已收录，计入再犯（2026-08-14 周蒸馏）

- 再犯 2026-08-19：媒体后处理的一行 Python 在 f-string 内调用 getchannel 时被 PowerShell 转义截断，报 SyntaxError 括号未闭合。

- 再犯 2026-08-20：用 PowerShell 调用包含 exec 多行字符串的 python -c，报 SyntaxError: unterminated string literal。
