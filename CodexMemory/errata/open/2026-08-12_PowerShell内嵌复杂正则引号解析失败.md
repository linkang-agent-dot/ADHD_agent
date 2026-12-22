# PowerShell内嵌复杂正则引号解析失败

- 日期：2026-08-12
- 现象：在shell_command中直接传含单双引号和负向前瞻的rg正则，PowerShell报Missing closing parenthesis
- 根因：JSON字符串、JavaScript字符串与PowerShell引号三层嵌套，正则中的引号提前终止了PowerShell参数
- 处理：拆分验证命令；哈希与Git状态用PowerShell，复杂HTML正则改用已有校验脚本或更安全的参数传递方式
- 状态：open

- 再犯 2026-08-12：逐文件远端审计命令ParserError Missing closing parenthesis

- 再犯 2026-08-14：在 [pscustomobject] 字段表达式里直接串接 Add-Type 和多条赋值语句，触发 Missing closing parenthesis ParserError。

- 再犯 2026-08-18：在Where-Object条件里混用布尔表达式、git命令、重定向与分号，触发Missing closing parenthesis解析错误。

- 再犯 2026-08-18：再次在PSCustomObject属性表达式里内嵌git命令、重定向和分号，触发Missing closing parenthesis。

- 再犯 2026-08-18：在括号表达式中用分号串 git show-ref 与 LASTEXITCODE，PowerShell 报 Missing closing parenthesis

- 再犯 2026-08-19：检查worktree分支存在性时，在[pscustomobject]字段表达式里直接嵌入git命令、分号和if，PowerShell报Missing closing parenthesis。

- 再犯 2026-08-19：检查视频路径是否存在于origin/dev时，把git命令与LASTEXITCODE用分号塞进括号表达式，触发Missing closing parenthesis

- 再犯 2026-08-19：解析两分支 ActvOnline 尼罗行时，单行复合 foreach 命令触发 Missing closing }。

- 再犯 2026-08-31：查询接口收到反斜杠加n，Trino 在首行报语法错误。

- 再犯 2026-10-30：组合exec调用JS出现missing closing parenthesis，工具未执行。
