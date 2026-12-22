# X3稀疏worktree只展开视频校验入口未带utils依赖

- 日期：2026-09-01
- 现象：补入scripts/check_video_assets.py后commit继续报ModuleNotFoundError: utils
- 根因：提交钩子脚本依赖同目录scripts/utils.py，稀疏范围仍不完整
- 处理：将scripts/utils.py一并加入两个worktree后再提交；以后直接展开scripts目录
- 状态：已修正
