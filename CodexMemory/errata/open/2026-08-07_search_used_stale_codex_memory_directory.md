# 搜索使用了已迁移的 Codex memory 目录

- 时间：2026-08-07
- 场景：检索“与她同游/与他同游”资料时并行搜索 KB、客户端与旧 memory 路径。
- 错误：传入 `C:\\Users\\linkang\\.Codex\\projects\\C--Users-linkang\\memory`，该目录已不存在，导致 `rg` exit 1，并让并行聚合调用整体标记失败。
- 影响：KB 已返回部分结果，但客户端 prefab/素材两个并行结果未正常展示，需要重跑。
- 正确做法：先以 `C:\\ADHD_agent\\CodexMemory\\MEMORY.md` 为索引；项目共享资料优先搜索 `C:\\ADHD_agent\\KB`，旧 Claude memory 仅从已确认存在的备份位置读取。并行 shell 调用应分别捕获非零退出，避免一项失败吞掉其他结果。
- 状态：open

## 再次发生

- 诊断本地 HTML 打开链路时，读取 `reference_jira.md` 又使用了同一已迁移 `.Codex\projects\...\memory` 旧前缀，并让 `Promise.all` 隐藏其他成功结果。
- 强化规则：任何 memory 文件都先由 `CodexMemory\MEMORY.md` 或 `rg --files` 解析真实路径；未确认存在的路径不得放进 fail-fast 并行聚合。
