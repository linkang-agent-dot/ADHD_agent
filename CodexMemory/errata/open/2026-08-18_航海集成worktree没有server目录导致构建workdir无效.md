# 航海集成worktree没有server目录导致构建workdir无效

- 日期：2026-08-18
- 现象：对voyage-dev-integration-clean worktree的server目录执行build报NotADirectory
- 根因：该worktree可能为稀疏检出，仅含客户端/配置所需路径，未先验证server目录存在
- 处理：先列worktree根目录与sparse配置；改选包含server的现有同树worktree或补齐必要稀疏路径
- 状态：已修正
