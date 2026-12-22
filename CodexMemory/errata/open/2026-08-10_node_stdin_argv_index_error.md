# Node stdin 脚本读取参数索引错误

- 日期：2026-08-10
- 任务：验证纪念卡 Demo 内联 JavaScript
- 现象：使用 `node - <path>` 执行 stdin 脚本时读取 `process.argv[1]`，实际得到 `-`，随后报 `ENOENT ... C:\Users\linkang\-`。
- 根因：Node 从 stdin 执行时 `argv[1]` 是脚本占位符 `-`，首个自定义参数位于 `argv[2]`。
- 处理：改用 `process.argv[2]`；后续 stdin Node 校验脚本固定按该索引读取首参数。
- 状态：open


- 再犯（由 2026-08-10_supreme_demo_singlefile_and_node_stdin_args.md 合并，2026-08-11）

- 再犯 2026-08-12：node - 参数被错误读取为 process.argv[1]，把短横线当成文件路径导致 ENOENT
