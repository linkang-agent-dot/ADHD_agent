# 反查不能混用TSV与protobuf字段名

- 日期：2026-11-04
- 现象：只读补核AchievePack121时以protobuf的TriggerParamVals访问TSV字典导致KeyError
- 根因：TSV实际字段TriggerParameter映射成导出字段TriggerParamVals，未遵守表头现查结果
- 处理：TSV按已读表头TriggerParameter、protobuf按TriggerParamVals分别核验，重新出证据
- 状态：已修正
