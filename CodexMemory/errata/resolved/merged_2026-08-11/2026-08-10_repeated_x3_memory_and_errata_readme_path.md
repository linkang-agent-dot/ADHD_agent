# 重复使用失效的 X3 memory 与 errata README 路径

- 日期：2026-08-10
- 任务：整理 9 月活动排期。
- 现象：按用户入口文件直接读取 `.Codex\projects\...\reference_x3_timecycle.md` 与 `errata\open\README.md`，两处均报路径不存在；同类问题已有 2026-08-07 记录。
- 根因：未先检查既有 errata/实际目录，错误假设入口路径与 README 位置仍有效。
- 处理：共享 memory 改从当前真源 `.claude\projects\...\memory` 读取；errata 格式从 `CodexMemory\errata\README.md` 读取。
- 状态：open
