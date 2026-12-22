# X3 通用知识库 Codex 路径不存在

- 日期：2026-08-07
- 任务：用赛米拉海盗船长资产制作纪念卡卡面
- 现象：按 AGENTS.md 的 `.Codex/projects/.../reference_x3_timecycle.md` 路径读取时报不存在。
- 根因：当前机器共享 memory 实际仍位于 `.claude/projects/...`，Codex 别名目录未同步该文件。
- 处理：改读 CLAUDE.md 真源列出的 `.claude/projects/...` 实际路径，并继续任务；后续复核路径迁移。
- 状态：open

- 再犯 2026-08-25：读取 reference_x3_timecycle.md 与 reference_x3_project_repo.md 时路径不存在。
