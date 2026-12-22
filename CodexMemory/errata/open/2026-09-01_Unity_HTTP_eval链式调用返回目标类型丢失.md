# Unity HTTP eval链式调用返回目标类型丢失

- 日期：2026-09-01
- 现象：GetGiftInfoByID(...).ChainCfgID 被错误解析为在 GiftMeta 上读取 ChainCfgID
- 根因：eval 链式方法调用在部分接口返回后未切换到真实返回对象类型
- 处理：复杂返回链改用 invoke-chain 或拆成窄探针，不用 eval 链式结果作结论
- 状态：已修正
