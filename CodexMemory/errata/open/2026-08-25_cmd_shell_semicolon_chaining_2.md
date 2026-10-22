# cmd shell semicolon chaining

- 日期：2026-08-25
- 现象：After recording the cmd.exe separator issue, a later cmd.exe query still used PowerShell-style single-quoted path, so rg received the quotes literally and failed.
- 根因：Command construction was not normalized per shell after the first correction.
- 处理：Use pwsh for PowerShell-style quoting; reserve cmd.exe only for quote-free/simple commands.
- 状态：已修正
