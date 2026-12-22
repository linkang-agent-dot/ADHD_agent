# PowerShell嵌套python-c转义导致语法错误

- 日期：2026-08-24
- 现象：通过exec_command运行python -c读取SQLite schema时，SQL字符串转义后被PowerShell截断，报括号未闭合。
- 根因：违反跨层复杂引号应走stdin或脚本文件的既有规则。
- 处理：不再用嵌套python -c；改用PowerShell原生或现有接口，必要时apply_patch创建短临时脚本后执行。
- 状态：已修正

- 再犯 2026-11-05：玩家登录流水查询a.appversion不存在导致SQL失败
