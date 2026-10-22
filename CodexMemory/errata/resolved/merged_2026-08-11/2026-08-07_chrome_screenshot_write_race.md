# Chrome headless 截图写入竞态

- 日期：2026-08-07
- 任务：验证凌霜六格 HTML 版式
- 现象：Chrome 已输出“written to file”，但紧随其后的 `Get-Item` 先执行并报文件不存在，命令整体 exit 1；稍后文件实际存在且可正常查看。
- 根因：headless Chrome 子进程完成截图落盘晚于命令返回/固定等待窗口。
- 处理：后续截图后用轮询 `Test-Path` 等待文件出现，不以一次 `Start-Sleep` 作为完成判据。
- 状态：open

