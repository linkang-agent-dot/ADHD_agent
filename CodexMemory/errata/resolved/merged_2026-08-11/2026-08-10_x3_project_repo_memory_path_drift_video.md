# X3 项目仓知识库路径漂移

- 日期：2026-08-10
- 任务：参考 x3-project 现役视频规格生成海妖皮肤视频
- 现象：按 AGENTS.md 中的 `.Codex` 路径读取 `reference_x3_project_repo.md` 报不存在；实际活跃文件位于 `.claude\projects\C--Users-linkang\memory\`。
- 根因：知识库索引仍指向已迁移或大小写漂移的旧目录。
- 处理：通过 `rg --files` 定位并读取活跃文件；本轮以 `C:\x3-project` 实物资产为最终规格依据。待索引统一修正。
- 状态：open
