# 知识库路径别名与实际目录不一致

- 日期：2026-08-10
- 任务：检索 X3 周年 / 万圣至尊皮肤与柳柳一周年旧皮方案
- 现象：按会话 AGENTS.md 的 `.Codex\projects` 路径及 memory 索引记录的 `KB\节日活动形式知识图谱.md` 读取时，文件不存在；实际文件分别位于 `.claude\projects` 与 `KB\方法论\节日活动形式知识图谱.md`。另 errata README 实际在 `errata\README.md`，不在 `errata\open\README.md`。
- 根因：上游规则/记忆中的路径尚未同步到当前磁盘目录结构，且 README 位置描述不精确。
- 处理：通过 `rg --files` 定位实际文件，改从真实路径读取；后续遇到同类缺失先做文件名定位，不假设别名目录一定存在。
- 状态：open
