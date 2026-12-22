# editor_reload status误带子命令不支持的参数

- 日期：2026-08-28
- 现象：status调用照搬stop/start的--project-path和--port，CLI报unrecognized arguments
- 根因：没有先读status --help，假设不同子命令参数相同
- 处理：逐个子命令先查help，status按实际无参接口调用
- 状态：已修正

- 再犯 2026-08-31：无参数调用 editor_reload.py 只返回 usage，未执行重载
