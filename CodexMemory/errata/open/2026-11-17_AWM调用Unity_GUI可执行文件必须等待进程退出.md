# AWM调用Unity GUI可执行文件必须等待进程退出

- 日期：2026-11-17
- 现象：远端Unity启动后PowerShell立即检查到空LASTEXITCODE并退出，AWM收尾杀了2个子进程
- 根因：GUI可执行文件在该PowerShell调用路径下异步返回，未显式Wait
- 处理：改Start-Process -WindowStyle Hidden -Wait -PassThru并检查进程ExitCode，日志写out目录
- 状态：已修正

- 再犯 2026-11-20：SS R4磁盘门正确拦截，Unity已退出但pwsh监督等待7分钟无退出码，CIM仅剩共享GUI Unity
