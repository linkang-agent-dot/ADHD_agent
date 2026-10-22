# X3 共享 memory 的 Codex 路径再次不存在

- 日期：2026-08-10
- 任务：补齐 X3 海妖形态概念图前读取项目知识库。
- 现象：读取 `C:\Users\linkang\.Codex\projects\C--Users-linkang\memory\reference_x3_timecycle.md` 报路径不存在。
- 根因：当前机器共享项目 memory 实际仍位于 `.claude\projects\...\memory`，用户给出的 `.Codex` 路由尚未落盘或未同步。
- 处理：只读回退到实际存在的 `.claude` 共享知识库；不创建平行副本，避免双真源。
- 状态：open
