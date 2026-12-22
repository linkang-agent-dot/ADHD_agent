# 共享主仓快照index drift须保留失败并重新完整快照

- 日期：2026-11-26
- 现象：R17首次窄备份raw index前后变化，snapshot verified=false；尚未叠加主仓文件
- 根因：索引元数据刷新造成raw字节漂移，24在途源SHA及逻辑索引和porcelain实际相同
- 处理：原样保留失败valid02，逐项核对源SHA/逻辑索引/status相同后创建独立valid03完整备份，所有还原引用统一指新快照，不改failed为verified
- 状态：已修正
