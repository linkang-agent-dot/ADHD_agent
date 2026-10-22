# 9 月英雄品质需求梳理时知识库与 Errata 路径漂移

- 日期：2026-08-10
- 任务：梳理 X3 9 月英雄品质提升对应开发需求
- 现象：按本轮 AGENTS.md 给出的 `.Codex\projects\...\memory` 路径读取两个 X3 memory 失败；随后误读 `errata\open\README.md` 也失败。
- 根因：当前机器共享项目 memory 的真实目录仍是 `.claude\projects\...\memory`；Errata 说明文件实际位于 `errata\README.md`，不是 `open` 子目录。
- 处理：通过同名文件定位真实路径，改从 `.claude` 目录读取；改读 `errata\README.md`，并将本次绕道当场记录。
- 状态：open
