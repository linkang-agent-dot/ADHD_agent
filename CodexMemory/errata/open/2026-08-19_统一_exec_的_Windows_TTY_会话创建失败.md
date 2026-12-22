# 统一 exec 的 Windows TTY 会话创建失败

- 日期：2026-08-19
- 现象：wait_server_info.py 使用 tty=true 时 CreateProcessW 失败
- 根因：当前 Windows PowerShell 宿主无法为该命令创建统一 PTY
- 处理：移除 tty 参数，以普通管道模式运行，ServerInfo 立即 ready
- 状态：已修正

- 再犯 2026-08-20：exec_command以tty=true启动python ExportTable.py时CreateProcessW报OS Error -1073283067

- 再犯 2026-08-20：PowerShell 里包含中文长路径和复杂 geq 表达式的 ffmpeg 命令在 tty=true 下无法创建统一进程。

- 再犯 2026-08-24：exec_command启用tty运行含git log动态范围的PowerShell循环时CreateProcessW拒绝启动

- 再犯 2026-08-24：exec_command以tty模式启动UnityPackageManager诊断实例时CreateProcessW报OS Error -1073283067

- 再犯 2026-08-25：状态检查与python ExportTable.py组合后以TTY启动，PowerShell CreateProcessW因跨层引号解析失败，导表未启动

- 再犯 2026-08-25：即使命令仅为python ExportTable.py，tty=true仍在CreateProcessW阶段失败，脚本未启动

- 再犯 2026-08-27：在 cwd 为 gdconfig 目录时用 exec_command tty=true 执行 gws auth login，CreateProcessW 对 WindowsApps pwsh 返回 OS Error -1073283067

- 再犯 2026-11-19：2004奇思妙想截图预览正常，但20秒录屏2s/12s均为-10013断线弹窗；同一exec中先输出抽帧再接库，模型尚未看到结果就写入reviewed=true并生成本地页。尚未上传。
