# 读取Codex执行记录须识别custom_tool_call格式

- 日期：2026-11-03
- 现象：为合入sha保护提取原始调用记录时，仅匹配function_call/arguments，未找到已执行的functions.exec而断言失败。
- 根因：当前Codex rollout把functions.exec记录为custom_tool_call/input，对应输出为custom_tool_call_output，不能沿用旧function_call字段。
- 处理：先检查命中记录实际payload字段，再按已观察原call_id提取原input/output；独立验收员逐对象核回原rollout一致，未重放合并操作。
- 状态：已修正
