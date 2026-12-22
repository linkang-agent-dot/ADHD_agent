# 稀疏worktree未物化HTML构建所需已跟踪参考图

- 日期：2026-08-31
- 现象：build_compare.py重建时报frost_t2_face1.png FileNotFoundError；git ls-tree显示文件已跟踪但worktree路径不存在
- 根因：客户端隔离worktree使用稀疏检出，脚本引用了稀疏范围外的MemorialCardUpgrade参考图
- 处理：先用git ls-tree与完整仓/KB真源确认文件，再对两张精确参考图使用git restore --ignore-skip-worktree-bits物化，重跑原失败命令
- 状态：open
