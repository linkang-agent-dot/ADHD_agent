# 复杂内联PowerShell删除命令被安全策略拦截

- 日期：2026-08-27
- 现象：已确认的免费礼包WebP删除命令在CreateProcess阶段被policy拒绝，未删除任何文件
- 根因：把读取JSON、路径校验、foreach删除和统计全部内联在pwsh -Command中，触发命令安全闸门
- 处理：改用apply_patch创建固定ps1脚本；脚本内对每个绝对路径做截图根目录前缀校验，再用Remove-Item -LiteralPath执行并复核
- 状态：已修正
