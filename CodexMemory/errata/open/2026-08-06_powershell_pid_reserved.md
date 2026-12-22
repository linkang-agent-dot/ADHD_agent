# MR1183 进程核验：误用 PowerShell 保留变量 `$PID`

- 时间：2026-08-06
- 场景：逐个查询 3080 Game/Map 监听进程及父进程。
- 错误：`foreach($pid in ...)` 触发 `Cannot overwrite variable PID because it is read-only or constant.`
- 原因：PowerShell 变量名不区分大小写，`$pid` 与只读自动变量 `$PID` 冲突。
- 绕道：改用任务专属变量名（如 `$targetProcessId`），并将单项诊断与主查询分开，避免后段错误污染前段 exit code。
- 防复发：PowerShell 循环变量不使用 `$pid/$home/$host` 等自动变量名；统一加任务语义前缀。

- 再犯（由 2026-08-06_rg_powershell_quote_broke_regex.md 合并，2026-08-11）

- 再犯（由 2026-08-07_powershell_data_function_reserved_keyword.md 合并，2026-08-11）
