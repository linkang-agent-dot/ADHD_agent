# PowerShell 传 SQL 双引号导致 query_trino 参数拆散

- 日期：2026-10-29
- 现象：WHERE event_paramter LIKE 含双引号的 JSON 片段时 query_trino 报 unrecognized arguments
- 根因：PowerShell 到 Python CLI 的跨层引号被剥离
- 处理：改用不含内层双引号的 SQL 条件或通过脚本 API 传 SQL，避免把 JSON 字面量嵌入 shell 参数
- 状态：已修正

- 再犯 2026-10-29：PowerShell 管道调用 claude -p 传 JSON 字符串后报 Invalid JSON provided to --settings

- 再犯 2026-10-29：查询 X3 挖孔关卡时，SQL LIKE 中双引号经 PowerShell 外层传参拆开，query_trino.py 报 unrecognized arguments。
