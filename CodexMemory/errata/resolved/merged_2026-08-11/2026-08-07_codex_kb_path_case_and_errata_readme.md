# Codex 知识库路径与 errata README 定位错误

- 时间：2026-08-07
- 任务：纪念卡 Demo 开工复核。
- 现象：按会话说明读取 `C:\Users\linkang\.Codex\projects\...` 失败；随后误读 `errata\open\README.md`，实际 README 位于 `errata\README.md`。并行读取里一个命令退出 1 导致其余结果没有返回。
- 根因：未先验证大小写/迁移后的实际目录；把“同目录 README”机械理解成 open 子目录；并行组合未隔离可能的非零退出。
- 处理：先枚举实际路径，再逐项读取；errata 模板固定读取 `C:\ADHD_agent\CodexMemory\errata\README.md`；探索型搜索单独执行并容忍零匹配。
- 状态：open
