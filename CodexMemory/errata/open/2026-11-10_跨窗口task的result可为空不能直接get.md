# 跨窗口task的result可为空不能直接get

- 日期：2026-11-10
- 现象：读取Claude尚未回写终态的task时result为null，直接result.get导致AttributeError
- 根因：按已完成任务dict结构读取跨窗口running任务，未先归一null
- 处理：先检查顶层字段与类型，以t.get(result) or {}兼容null；失败/完成以真实回执和接班窗口资源盘点交叉核实，不按running状态重提
- 状态：已修正
