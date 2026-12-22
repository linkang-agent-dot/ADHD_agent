# 手写本地服启动器遗漏Resource工作目录导致加载旧Hotfix

- 日期：2026-11-09
- 现象：参数和exe相同但CWD误设bin，录屏期加载旧binHotfix缺19券包；还原299产物后Game/Center因TypeLoad退出
- 根因：启动快照仅记录exe/args未记录cwd；未沿官方local_session cwd=server/Resource起服，把启动上下文错误误判成需同步27份DLL
- 处理：以官方local_session为优先；快照记录exe+args+cwd；恢复原Resource cwd和299原字节后日志Server Start Success，撤回通用27份同步建议
- 状态：已修正

- 再犯 2026-11-09：server/Resource/logs目录存在但无game-3080日期日志，Get-Content报不存在；实际日志仍在宿主bin/logs

- 再犯 2026-12-16：录到新飞艇 HUD 已切换，船身仍未入画；等待条报 7 秒。
