# MR1183 本地服隔离环境：Windows symlink 权限失败

- 时间：2026-08-06
- 场景：在 `C:\x3-wt-mr1183` 运行 DebugUtils `server_env.py prepare` 创建服务端到客户端资源的链接。
- 错误：`OSError: [WinError 1314] 客户端没有所需的特权`，首次创建目录符号链接即失败。
- 原因：当前 Windows 会话未获得创建 symbolic link 所需权限；目标目录存在，但普通用户不能按脚本默认方式建 symlink。
- 绕道：先检查脚本是否支持 junction；不支持时在隔离 worktree 内用 PowerShell `New-Item -ItemType Junction` 创建同目标目录联接，不请求提权、不改主仓。
- 防复发：Windows 本地服 worktree 环境准备先探 `server_env.py prepare --help` 的 link-mode；无选项则默认 junction，不直接假定 symlink 权限可用。

- 再犯 2026-08-12：用户要求重置赛米拉且历史上下文已有本地3080，收到玩家28297后仍做多轮日志与工具路径搜索；首次执行telnet_eval又误传不存在的--env参数。

- 再犯 2026-12-08：搜索用到不存在的 tests 或 server/CSSharedHotfix 目录并报错
