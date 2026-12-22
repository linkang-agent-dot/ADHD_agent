# X3 稀疏 worktree 初始化后复核 Git hooks 真身

- 日期：2026-11-26
- 现象：从已验证基线新建 D 盘稀疏 worktree，首次检出后四个 .githooks 被标记修改，pre-push 现场是 3 行 Git LFS 包装；若直接提交推送会漏正常工程检查。
- 根因：在新 worktree 初始化后观测到 hook 路径内容由基线的完整脚本变成 LFS 包装，而 core.hooksPath 仍指向隔离工作区 .githooks。没有把这一状态当成业务 diff。
- 处理：只在隔离 worktree 按 HEAD 恢复四个有证据的自动生成脚本并补 sparse scripts 依赖，复核 hooks diff 空；git lfs env 实证 LocalMediaDir 和 TempDir 均在 D 盘。无主仓工作区或 E 盘写入。
- 状态：已修正
