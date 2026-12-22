# 调用 WndMgr.Show 时未提供重载参数类型

- 日期：2026-08-25
- 现象：MCP invoke UI.WndMgr.Show 只传数字 ID，三个可选参数重载仍同时匹配，报 AmbiguousMatchException
- 根因：dispatcher 按参数数量筛重载，不会依据首参运行时值自动区分 Int32/Type/UIData
- 处理：从错误签名读取完整方法参数，后续用完整 argTypes 精确选择 Int32 重载；不再裸调 Show
- 状态：已修正

- 再犯 2026-08-26：HTTP MCP invoke UI.WndMgr.Show 传8参数仍报 AmbiguousMatchException
