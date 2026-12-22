# 指令中的旧 Codex memory 路径当前不存在

- 日期：2026-08-06
- 场景：查找本地服 telnet 工作流。
- 错误：直接把 AGENTS 中的 `C:\Users\linkang\.Codex\projects\C--Users-linkang\memory` 作为 rg 搜索根。
- 结果：目录不存在，rg exit 1。
- 正确做法：先用 `Test-Path` 验证知识库根；当前应优先在 `C:\ADHD_agent\CodexMemory`、`C:\ADHD_agent\KB` 或实际存在的共享 memory 根中检索。
- 防复发：文档路径可能迁移，任何非工作区固定路径在递归搜索前先做存在性检查。
- 复发：2026-08-07 继续纪念卡系统开工时再次直接读取指令中的 `.Codex` 路径失败；已改从实际存在的 `.claude` 共享 memory 根读取。后续所有指令给出的 memory 文件先 `Test-Path`，不存在即查同项目的 `.claude` 真源。

- 再犯（由 2026-08-06_x3_merge_audit_memory_path_missing.md 合并，2026-08-11）

- 再犯（由 2026-08-07_x3_timecycle_memory_path_missing.md 合并，2026-08-11）

- 再犯（由 2026-08-10_codex_project_memory_path_missing_during_ui_review.md 合并，2026-08-11）

- 再犯（由 2026-08-10_festival_graph_kb_path_missing.md 合并，2026-08-11）

- 再犯（由 2026-08-10_rg_missing_optional_memory_root.md 合并，2026-08-11）

- 再犯（由 2026-08-10_x3_client_ui_workflow_kb_path_missing.md 合并，2026-08-11）

- 再犯（由 2026-08-12_X3旧Codex_memory索引路径不存在.md 合并，2026-08-12）
