# 再次给client.py使用不存在的base-url参数

- 日期：2026-08-27
- 现象：client.py ping 报 unrecognized arguments --base-url
- 根因：没有按已知接口使用全局 --host/--port，错误套用了HTTP客户端参数
- 处理：后续固定使用 python client.py --host 127.0.0.1 --port 21891 ping，并在调用前以 -h 输出为准
- 状态：已修正

- 再犯 2026-08-27：把 --port 放在 ping 子命令后，CLI 报 unrecognized arguments

- 再犯 2026-08-27：调用 client.py ping --port 21891 报 unrecognized arguments

- 再犯 2026-08-31：调用 client.py ping --port 21891 时 argparse 返回 unrecognized arguments。
