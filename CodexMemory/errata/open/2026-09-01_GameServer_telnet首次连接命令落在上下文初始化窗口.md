# GameServer telnet首次连接命令落在上下文初始化窗口

- 日期：2026-09-01
- 现象：telnet_eval 首次连26080直接执行1+1返回 client context lost，随后才打印 ScriptEngine initialized
- 根因：端口先给空提示符，REPL脚本上下文在首条输入后才初始化，工具误判prompt已就绪
- 处理：首次连接先发空行或只读!status完成握手，断开后重连再执行诊断表达式
- 状态：已修正
