# dnfile属性表未核None就直接读rows

- 日期：2026-11-17
- 现象：Cpp2IL未注入属性的DummyDLL无CustomAttribute表，探查脚本读rows报AttributeError
- 根因：未核结构可选表是否存在
- 处理：先检查元数据表形状；按Cpp2IL文档启用attributeinjector后再取原生地址，不把DummyDLL方法RVA当原生地址
- 状态：已修正
