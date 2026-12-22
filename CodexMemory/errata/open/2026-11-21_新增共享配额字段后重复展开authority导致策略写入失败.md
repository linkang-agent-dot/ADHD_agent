# 新增共享配额字段后重复展开authority导致策略写入失败

- 日期：2026-11-21
- 现象：limits_for新增authority后，dict显式authority与**limits重复，record_unified_policy TypeError，策略尚未落盘。
- 根因：扩展共享helper返回字段时未核调用方显式参数重名。
- 处理：移除调用方重复authority，单独重跑策略脚本成功；分时8边界通过，夜间最小1款。
- 状态：已修正
