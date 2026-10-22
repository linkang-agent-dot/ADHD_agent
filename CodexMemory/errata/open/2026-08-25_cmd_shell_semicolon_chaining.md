# cmd shell semicolon chaining

- 日期：2026-08-25
- 现象：Using a semicolon between two tsv_edit calls under cmd.exe passed the second command as arguments to the first.
- 根因：PowerShell command separator semantics were incorrectly assumed under cmd.exe.
- 处理：Run each config query in a separate exec_command call.
- 状态：已修正
