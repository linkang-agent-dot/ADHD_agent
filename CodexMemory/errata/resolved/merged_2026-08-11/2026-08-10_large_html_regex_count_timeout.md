# 40MB 自包含 HTML 全文多轮正则统计超时

- 日期：2026-08-10
- 任务：验证纪念卡升级 UI 出图验收看板
- 现象：对 40.5MB、含大量 base64 的最终 HTML 连续执行多个全文件正则计数，PowerShell 在 30 秒超时。
- 根因：数量结构实际位于 20KB 级模板，但验证误扫了 40MB base64 成品，做了无意义的大文本遍历。
- 处理：媒体 URI 完整性继续在最终 HTML 验；页面项目数量、ID 分类和 DOM 结构改查轻量 `review_board.template.html`。
- 状态：open
