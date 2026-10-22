# Chrome headless 截图写入晚于进程返回

- 日期：2026-08-07
- 任务：验证皮肤双页签 HTML。
- 现象：Chrome 输出“bytes written”，但紧随其后的 `Test-Path` 仍返回 false，命令被误判为截图缺失。
- 根因：headless Chrome 进程退出与截图文件对 PowerShell 可见之间存在短暂写入竞态。
- 处理：不重跑生成；下一步直接复查目标文件。以后截图命令结束后先用短轮询检查文件存在且长度稳定，再判失败。
- 状态：open
