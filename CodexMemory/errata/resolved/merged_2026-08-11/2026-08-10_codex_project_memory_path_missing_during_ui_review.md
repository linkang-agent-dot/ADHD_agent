# UI 复核时 Codex 项目 memory 路径已失效

- 日期：2026-08-10
- 场景：按 AGENTS.md 加载 X3 客户端新 UI 工作流与 TimeCycle 知识库。
- 现象：`C:\Users\linkang\.Codex\projects\C--Users-linkang\memory\reference_x3_client_new_ui_workflow.md` 与 `reference_x3_timecycle.md` 均报路径不存在。
- 原因：AGENTS.md 记录的项目 memory 根路径与当前磁盘实际目录发生漂移，未先解析真实位置。
- 修正：先在 `.Codex` / `.codex` / 共享 KB 中用 `rg --files` 按文件名定位，再读取真实文件；若确实不存在，记录为上游索引失效并使用当前共享 KB 替代。
- 防复发：所有 memory 路径在读取前先 `Test-Path`；失败时按文件名检索，不重复硬编码调用。
