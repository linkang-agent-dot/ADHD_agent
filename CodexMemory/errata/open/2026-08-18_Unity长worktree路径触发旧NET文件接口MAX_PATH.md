# Unity长worktree路径触发旧NET文件接口MAX_PATH

- 日期：2026-08-18
- 现象：Unity首次导入时MemoryProfiler包文件实际存在但反复DirectoryNotFound，每个资产导入都被拖慢
- 根因：worktree工程路径过长，Unity 2022内部File.ReadAllText仍受旧MAX_PATH限制
- 处理：保留Library缓存，给工程建立短路径junction后用短projectPath重启Unity
- 状态：已修正
