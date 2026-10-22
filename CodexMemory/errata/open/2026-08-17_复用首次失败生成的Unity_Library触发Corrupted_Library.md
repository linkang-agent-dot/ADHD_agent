# 复用首次失败生成的Unity Library触发Corrupted Library

- 日期：2026-08-17
- 现象：补齐Packages后重启仍弹Corrupted Library Detected
- 根因：首次UPM失败已在隔离工程写入不完整ArtifactDB，后续启动继承了污染状态
- 处理：不删除旧Library，另建无Library的影子项目根并将Assets/Packages/ProjectSettings链接到worktree
- 状态：已修正
