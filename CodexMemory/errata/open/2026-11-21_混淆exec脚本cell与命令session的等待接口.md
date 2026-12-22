# 混淆exec脚本cell与命令session的等待接口

- 日期：2026-11-21
- 现象：对exec_command返回的session_id40381调用functions.wait，工具报stale code-mode host generation
- 根因：误把命令session_id当functions.exec的cell_id
- 处理：只有exec返回Script running with cell ID才用functions.wait；exec_command会话使用write_stdin，已完成会话不再轮询
- 状态：已修正
