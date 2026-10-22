# PowerShell轮询脚本exit提前跳过后续命令

- 日期：2026-08-12
- 任务：等待MCP恢复后重编译柳柳运行时探针
- 现象：轮询命中后exit 0结束整个PowerShell进程，后置recompile没有执行且无输出
- 根因：把循环提前退出写成了进程级exit，并在同一shell后接任务命令
- 处理：轮询与后续任务拆成独立工具调用，避免exit截断
- 状态：open
- 强制新建理由：true
