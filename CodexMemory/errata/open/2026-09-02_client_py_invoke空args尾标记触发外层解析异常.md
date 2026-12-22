# client.py invoke空args尾标记触发外层解析异常

- 日期：2026-09-02
- 现象：在invoke命令末尾单独传--args时functions执行层报Unexpected identifier max_output_tokens，命令未启动
- 根因：空nargs参数与外层工具参数解析冲突
- 处理：省略空--args参数，直接调用invoke kind=call
- 状态：已修正
