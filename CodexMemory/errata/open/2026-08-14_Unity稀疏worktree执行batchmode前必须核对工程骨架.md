# Unity稀疏worktree执行batchmode前必须核对工程骨架

- 日期：2026-08-14
- 现象：直接检查 isolated/client 的 ProjectSettings 发现不存在，命令读取失败。
- 根因：隔离worktree只展开了功能路径，未先确认 ProjectSettings/Packages 工程骨架是否包含。
- 处理：先核对 sparse 路径与运行中 Unity 命令行；需要 batchmode 时补齐工程骨架或改用现有 Editor。
- 状态：已修正

- 再犯 2026-08-17：选择merge-nile-compass worktree冷启动前读取client/Packages/manifest.json失败，目录并不完整

- 再犯 2026-08-18：4个VideoClip均LOAD_OK，但AssetPreview等待30秒仍不返回完整视频帧
