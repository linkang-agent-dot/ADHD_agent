# 甘特图预览验证再次误走 Browser file URL

- 日期：2026-08-10
- 任务：将本地甘特图 HTML 中的预览图放大 2–3 倍并验证。
- 现象：修改完成后尝试让 Browser 打开 `file:///C:/.../september-dual-gantt-with-previews.html`，被 URL 安全策略拒绝；随后又按过时路径读取 `errata/open/README.md`，实际 README 位于 `errata/README.md`。
- 根因：未先复用已有错误仓库中“Browser 禁止本地 file URL”的已知结论，也未按已记录的 README 真路径执行。
- 处理：停止浏览器绕道，改用 HTML/srcdoc 解码、CSS 断言和 data URI 完整性检查；后续本地 HTML 验证在调用 Browser 前先查对应 memory/errata，README 固定读取 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 状态：open
