# Unity CLI托管终端缺ALLUSERSPROFILE

- 日期：2026-08-21
- 现象：重启Editor执行unity open报Unable to resolve config folder: ALLUSERSPROFILE is not set。
- 根因：未执行已知Unity CLI环境前置。
- 处理：仅为当前PowerShell进程设置ALLUSERSPROFILE=C:\ProgramData后重试，不改系统环境变量。
- 状态：已修正

- 再犯 2026-08-21：unity open把实际存在的2022.3.61f1c1判断为未安装并进入交互选版本。

- 再犯 2026-11-09：isPlaying set传[false]被当作JArray拒绝
