# Codex 知识库路由根目录漂移

- 日期：2026-08-11
- 任务：X3 英雄品质 UI 元素拆分与 Demo 拼装
- 现象：按用户粘贴的 AGENTS.md 路由读取 `C:\Users\linkang\.Codex\projects\...\memory`，文件不存在；实际共享知识库位于 `C:\Users\linkang\.claude\projects\...\memory`。同时再次误按文字说明读取 `errata\open\README.md`，实际 README 位于 `errata\README.md`。
- 根因：会话内 AGENTS.md 的 Codex memory 路径与当前机器实际同步目录不一致；执行前未先解析存在的根目录。README 路径问题属于已有教训的再次复发。
- 处理：先枚举 `.claude/.codex` 实际目录并切换到存在的 `.claude` 共享 KB；errata 格式固定从父目录 README 读取。后续路由先 `Test-Path`，缺失时只在同一用户目录下解析大小写/同步根漂移，不盲目扩散搜索。
- 补充现象：`L1_game_ux` 写死的工作目录 `E:\AIProgram\A-X3Gxd` 在本机也不存在，直接把它加入 `rg` 多路径搜索导致整条命令退出 1。
- 补充处理：技能声明目录先 `Test-Path`；不存在时以当前 KB 案子目录为功能工作目录，并只搜索已存在路径。
- 状态：已修正
