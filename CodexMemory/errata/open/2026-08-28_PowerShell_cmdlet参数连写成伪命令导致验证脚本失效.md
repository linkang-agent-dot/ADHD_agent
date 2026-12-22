# PowerShell cmdlet参数连写成伪命令导致验证脚本失效

- 日期：2026-08-28
- 现象：把 Select-Object -First 与 Format-Table -AutoSize 写成 Select-Object-First / Format-Table-AutoSize，命令不存在并连带空值错误
- 根因：为了压缩命令误删了PowerShell cmdlet与参数之间的空格
- 处理：cmdlet参数保持标准空格；验证拆成短命令并在Split前断言行存在
- 状态：已修正
