# ExportTable 超时后残留进程导致并发导表污染

- 日期：2026-08-12
- 现象：短超时运行 ExportTable.py 后子进程仍存活，随后再次运行时在 GenProto serialize_data 报 module __pycache__ has no attribute C。
- 根因：shell 超时只结束外层调用，未确认 ExportTable 子进程终止；同一 worktree 两个导表进程并发写 temp_dev。
- 处理：精确确认并结束本轮残留 ExportTable PID，后续导表首次即给足超时并在重试前检查同路径进程。
- 状态：open

- 再犯 2026-08-13：ExportTable.py 遍历 temp_dev/python_pb 时对目录 __pycache__ 组装 C__pycache__ 并序列化失败。

- 再犯 2026-11-05：删除前安全断言停止；命中的pwsh命令行是本轮here-string检查脚本自身，包含候选路径字面量。未执行删除。
