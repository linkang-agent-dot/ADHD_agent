# 停止自建预览进程后的空结果被标记为失败

- 日期：2026-08-05
- 任务：切换本地 Demo 预览端口
- 现象：对本轮自建 PID 51160 执行 `Stop-Process` 后，同一命令继续 `Get-Process -ErrorAction SilentlyContinue` 验证，整体 exit 1 且无输出。
- 根因：进程停止/已退出后，验证查询的“零结果”影响复合命令退出码；再次把动作与空结果验证混在一条命令。
- 处理：停止动作后用独立命令验证；零结果视为已停止，不当作失败。后续预览服务使用新端口并单独检查 listener。
- 状态：open

- 再犯（由 2026-08-06_powershell_getprocess_empty_exit1.md 合并，2026-08-11）

- 再犯 2026-08-13：用 -OwningProcess 传两个 PID 时命令失败并中断后续日志检查

- 再犯 2026-08-17：Get-NetTCPConnection 对 UPM 子进程无连接返回非零，遮蔽了前半段成功的进程状态输出

- 再犯 2026-08-17：Get-Command csc -ErrorAction SilentlyContinue以exit1结束工具调用

- 再犯 2026-08-18：Unity与UPM已停止，Get-Process无匹配返回exit1被工具判失败

- 再犯 2026-09-01：核验到 PID 后执行 Stop-Process，进程在命令到达前已结束，产生 Cannot find process

- 再犯 2026-11-20：读lw_retake_camera_stage脚本报不存在；该名字来自对方带ErrorAction SilentlyContinue的试探命令
