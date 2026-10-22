# X3 客户端新 UI 工作流知识库索引路径失效

- 日期：2026-08-10
- 场景：制作独立万圣节 HTML 前，按 AGENTS.md 读取前端/UI 触发知识库。
- 现象：`C:\Users\linkang\.Codex\projects\C--Users-linkang\memory\reference_x3_client_new_ui_workflow.md` 不存在，批量读取命令退出码 1。
- 同批复核：`reference_x3_timecycle.md` 在相同 `.Codex\projects\...\memory` 旧目录下也不存在，证明不是单文件偶发缺失。
- 原因：AGENTS.md 中登记的路径与当前磁盘实际位置不一致或文件已迁移。
- 修正：先用 `rg --files` 定位同名文件；找不到则只读取仍存在的 GUI 权威知识库并继续当前纯 HTML 任务。
- 防复发：批量读取知识库前先检查路径存在性；对可选的补充文档与强制文档分开调用，避免单个缺失导致整批无输出。
