# C 盘清理扫描的工具探测与 errata 路径

- 日期：2026-08-10
- 任务：盘点并清理 C 盘，必要时将有用内容迁移到 D 盘。
- 现象：组合探测 `diskusage.exe, du.exe, robocopy.exe` 时，本机缺少 `du.exe`，导致命令整体返回 exit 1，尽管磁盘容量和其余工具结果有效；随后按入口文字读取 `errata\open\README.md`，实际 README 位于 `errata\README.md`；`diskusage.exe /?` 按工具约定返回 1，正式扫描又因当前会话无管理员权限被拒绝；首次 PowerShell 全量扫描把单个反斜杠传给 `-split` 正则，逐文件报 `Invalid pattern` 并最终超时；后续组合查询又把 `foreach` 语句结果直接接管道，触发空管道解析错误；`docker system df` 在 Docker 守护进程未运行时持续无响应，约一分钟后人工终止；尝试通过 MuMu 自带 ADB 只读查询虚拟机内部占用时，设备处于 `offline`，命令失败且启动了本机 ADB daemon。
- 根因：把可选工具探测放进同一条严格退出码命令；入口规范中的 README 路径与当前仓库结构不一致；未先确认 `diskusage.exe` 的提权要求与帮助命令退出码语义；未对 PowerShell 正则转义做小样验证就启动全量遍历；未先把 `foreach` 输出赋给变量再接管道。
- 处理：不再依赖 `diskusage.exe`，改用普通权限 PowerShell 只读遍历并跳过无权访问/重解析目录；目录分组改用字符码 92 的 `IndexOf`，先小样验证再全量运行；Docker 未启动时不调用 CLI 容量查询，只按目录占用列为待评估；MuMu 内部空间改走官方界面的磁盘清理/备份迁移流程，不继续绕过 ADB 离线状态；errata 格式固定读取父目录 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 状态：open

- 再犯 2026-08-20：在 PowerShell 中直接执行 adb devices，命令不在 PATH，工具调用失败。
