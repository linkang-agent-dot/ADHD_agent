# X3 UI workflow memory 的 Codex 路径不存在

- 日期：2026-08-06
- 任务：把至尊静态形态图加入 Demo 外层评审网页
- 现象：按 AGENTS.md 给出的 `C:\\Users\\linkang\\.Codex\\projects\\C--Users-linkang\\memory\\reference_x3_client_new_ui_workflow.md` 读取失败；扩大到整个用户目录搜索时又扫入 AppData 并产生大量拒绝访问噪音。
- 根因：当前机器该文件只存在于 `.claude\\projects...` 与 `.claude-personal\\projects...`，`.Codex` 对应文件尚未同步；搜索范围也不应扩到整个用户目录。
- 处理：本次读取 `.claude\\projects\\C--Users-linkang\\memory\\reference_x3_client_new_ui_workflow.md` 作为共享上游真源；后续先定向检查 `.Codex/.claude` 两个 memory 根，不再全盘扫 AppData。
- 状态：open
