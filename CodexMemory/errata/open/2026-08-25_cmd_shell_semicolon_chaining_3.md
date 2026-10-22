# cmd shell semicolon chaining

- 日期：2026-08-25
- 现象：A later pre-push check again chained cmd.exe commands with semicolons, so the remote SHA output was invalid.
- 根因：The command was composed for PowerShell while explicitly selecting cmd.exe.
- 处理：All subsequent multi-command checks use separate exec_command calls or pwsh.
- 状态：已修正
