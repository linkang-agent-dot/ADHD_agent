# DebugUtils local_session 无法识别裁剪 worktree

- 日期：2026-08-20
- 现象：对 local-dev-3080-20260818 执行 local_session start，因缺 client/ProjectSettings/ProjectVersion.txt 报找不到 repo root
- 根因：该历史服务端 worktree 不是完整客户端检出，而 local_session 强制要求完整 client+server 根结构
- 处理：复用已核验的 GameServer/MapServer 可执行文件和原始命令行参数直接启动，并用端口与服务端配置 dump 验证
- 状态：已修正

- 再犯 2026-08-31：local_session.py start 在现有完整X3仓中因 MakeLink 目标已是实体目录，prepare.links 报 exists_and_is_not_symlink，服务器未启动。
