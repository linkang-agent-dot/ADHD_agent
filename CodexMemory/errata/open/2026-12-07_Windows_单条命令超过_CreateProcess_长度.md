# Windows 单条命令超过 CreateProcess 长度

- 日期：2026-12-07
- 现象：长 C# here-string 随 PowerShell 命令启动时 os error 206，未落盘
- 根因：把整个长源文件装进 exec_command 的进程参数
- 处理：长源码走 apply_patch 或拆分落盘，避免 shell 参数超长
- 状态：已修正

- 再犯 2026-12-11：实际运行日志已经写 OPENED，Python 等待器仍误超时
