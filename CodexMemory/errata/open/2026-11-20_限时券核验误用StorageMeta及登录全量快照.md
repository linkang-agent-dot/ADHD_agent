# 限时券核验误用StorageMeta及登录全量快照

- 日期：2026-11-20
- 现象：券画面11张但StorageMeta读0；重连前登录字段0条重连后19条，误触发丢券断言
- 根因：230014是ItemID，LCardOptionalMgr按CCustomCard配置ID索引；Meta.limitTimeItems不随增量通知实时更新，实际缓存是LCardOptionalMgr.m_Items
- 处理：按CCustomCard.ItemID反查配置key取券数；从实际m_Items按cfgID和deadlineTs聚合数量，复跑真实断线重连19条一致。测试探针修正，不改业务源码；早先空快照不当实例保留证据
- 状态：已修正
