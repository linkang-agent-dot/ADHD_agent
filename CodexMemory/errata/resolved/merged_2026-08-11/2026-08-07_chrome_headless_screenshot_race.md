# Chrome headless 截图完成检测竞争

- 时间：2026-08-07
- 任务：纪念卡 HTML Demo 视觉验证。
- 现象：Chrome 已输出“bytes written”，但 PowerShell 紧接着 `Test-Path` 时文件尚未可见，命令被误判为截图失败。
- 根因：直接调用 Chrome 后，截图落盘与进程返回/控制台输出之间存在短暂竞态。
- 处理：截图命令后用短轮询等待目标文件出现并检查长度，再判失败；不根据第一瞬间的 `Test-Path` 下结论。
- 状态：open
