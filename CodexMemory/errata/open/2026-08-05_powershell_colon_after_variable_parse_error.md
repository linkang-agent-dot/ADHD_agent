# PowerShell 变量后接冒号导致解析失败

- 日期：2026-08-05
- 任务：修正 X3 英雄皮肤三档定位长单行HTML模板
- 现象：断言报错字符串写成 `found $n:`，PowerShell 将冒号误判为变量作用域语法并抛出 ParserError；命令在读取和写入前即终止，目标文件未改动。
- 根因：双引号字符串中变量名后直接跟 `:` 时未使用 `${n}` 明确边界。
- 处理：将错误信息改为 `found ${n}:` 后重跑；涉及长单行模板继续使用逐短语计数断言，确保每个目标只替换一次。
- 状态：open

- 再犯 2026-08-14：创建替代 MR 时含中英文标点和换行的 description 触发 ParserError

- 再犯 2026-08-19：Meta GUID 校验脚本及首次错误记录文本都把变量名紧邻冒号书写，PowerShell 把冒号解释为作用域语法并报 ParserError。

- 再犯 2026-08-21：从既有HTML按关键词循环抽取摘要时，while条件中的IndexOf赋值与比较括号不匹配，ParserError提示缺少右花括号。

- 再犯 2026-08-24：最终验收只读脚本报 Missing 'in' after variable in foreach loop
