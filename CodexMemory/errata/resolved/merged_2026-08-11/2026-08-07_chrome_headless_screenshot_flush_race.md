# Chrome headless 截图落盘时序误判

- 日期：2026-08-07
- 任务：至尊抽奖与切换预览 Demo v2 浏览器验收
- 现象：Chrome 输出“bytes written to file”，但紧随命令的 `Test-Path` 先执行并报截图未创建；数秒后文件实际存在。
- 根因：Windows 下直接调用 Chrome headless 时主进程返回与截图文件最终落盘存在短暂竞态。
- 修正：后续截图后用有限轮询（例如每 200ms、最多 5 秒）等待 `Test-Path` 成功，再判失败；已有截图直接按实际文件验收。
- 状态：已记录，当前截图实际生成成功。
