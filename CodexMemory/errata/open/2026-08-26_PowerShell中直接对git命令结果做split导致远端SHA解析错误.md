# PowerShell中直接对git命令结果做split导致远端SHA解析错误

- 日期：2026-08-26
- 现象：双仓远端核验把git ls-remote与-split写在同一表达式中，得到错误SHA并触发Not a valid object name
- 根因：PowerShell命令调用与-split运算符优先级混用，未先保存原始行
- 处理：先把git ls-remote输出存入变量，再对变量单独-split取首列并核验
- 状态：已修正
