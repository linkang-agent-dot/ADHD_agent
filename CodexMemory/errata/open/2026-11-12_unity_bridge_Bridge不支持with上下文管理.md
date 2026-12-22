# unity_bridge.Bridge不支持with上下文管理

- 日期：2026-11-12
- 现象：with Bridge调用TypeError缺少__exit__
- 根因：已读API仍套用常见context manager接口
- 处理：按实际API创建Bridge，try/finally调用close，不再假设上下文协议
- 状态：已修正
