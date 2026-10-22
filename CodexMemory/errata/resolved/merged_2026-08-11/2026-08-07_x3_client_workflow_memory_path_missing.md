# X3 客户端工作流 memory 路径不存在

- 日期：2026-08-07
- 任务：排查纪念卡 Demo 发送版破图
- 现象：按 AGENTS.md 给出的 `C:\Users\linkang\.Codex\projects\C--Users-linkang\memory\reference_x3_client_new_ui_workflow.md` 读取时文件不存在，导致同一条读取命令部分失败。
- 根因：AGENTS.md 中登记路径与当前本机 memory 实际位置/命名不同，未先验证文件存在。
- 处理：已完整读取 `systematic-debugging` 与共享 GUI 知识；当前问题通过 HTML 依赖链取证解决。后续读取该 memory 前先用 `rg --files` 定位真实路径，再回补索引。
- 状态：open
