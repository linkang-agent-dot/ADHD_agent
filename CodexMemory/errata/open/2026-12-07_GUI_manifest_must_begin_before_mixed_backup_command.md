# GUI manifest must begin before mixed backup command

- 日期：2026-12-07
- 现象：Preparing R2 evidence and source backups in one shell invocation matched the GUI write gate before begin.
- 根因：The command text contained UI .cs paths before this session had a GUI evidence ledger.
- 处理：Run gui_sop begin first, then write the inspection and check it before editing client files.
- 状态：已修正

- 再犯 2026-12-08：R3 Phase A 执行检查时误用了 begin 的 session-id 参数
