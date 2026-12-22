# cmd shell semicolon chaining

- 日期：2026-08-25
- 现象：Using a semicolon between two tsv_edit calls under cmd.exe passed the second command as arguments to the first.
- 根因：PowerShell command separator semantics were incorrectly assumed under cmd.exe.
- 处理：Run each config query in a separate exec_command call.
- 状态：已修正

- 再犯 2026-08-28：为移除已核验Junction，给exec_command指定shell=cmd.exe并传rmdir字面路径，返回exit123路径语法错误，链接未删除。

- 再犯 2026-08-31：cmd /c命令中错误加入反斜杠转义双引号，导致反斜杠被当成命令

- 再犯 2026-09-01：调用unity_prefab_tree时命令引用[0]，但exec_command只传cmd未传参数，导致路径为空且脚本把8当路径
