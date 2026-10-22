# 在超大 base64 HTML 上跑全局正则超时

- 时间：2026-08-07
- 任务：把纪念卡实机按钮样式降级为 CSS Demo 样式。
- 现象：对 26MB、含多段 base64 的 HTML 使用多个 `[^}]*` 全局正则统计，PowerShell 超时。
- 根因：不该让正则扫描整份超大内嵌文件；base64 使匹配代价和内存开销放大。
- 处理：对已知唯一 CSS selector 使用 `IndexOf(selector)` + 查找紧随其后的首个 `}` 做定点替换，不再全局正则扫 data URI。
- 状态：open
