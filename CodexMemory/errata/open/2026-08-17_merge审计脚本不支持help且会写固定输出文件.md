# merge审计脚本不支持help且会写固定输出文件

- 日期：2026-08-17
- 现象：对 merge_tsv_audit.py/merge_strict_cell_audit.py 传 --help 时脚本将其当作 merge ref 执行，其中 strict 脚本写了固定的 merge_strict_audit_out.txt
- 根因：未先读取脚本参数入口，错误假设支持 argparse --help；且未预判固定输出副作用
- 处理：后续先读脚本 main/参数段；运行 strict audit 前先记录并保护工作区同名输出文件，避免覆盖用户未跟踪产物
- 状态：已修正
