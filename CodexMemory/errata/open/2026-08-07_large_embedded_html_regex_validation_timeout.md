# 大型内嵌媒体 HTML 用正则逐项校验导致超时

- 日期：2026-08-07
- 任务：重构 111MB 单文件 HTML 的互动入口层级
- 现象：每个替换项都用正则扫描整份含巨量 base64 的 HTML，命令运行 121 秒后超时；原文件未被写入，未产生临时文件。
- 根因：对超大单行文本使用多轮正则计数，复杂度和常数开销远高于字面量查找。
- 处理：先验证原文件未变，再改用 `IndexOf` + 字面量 `Replace`、一次原子写回；后续此类内嵌媒体 HTML 禁止用正则跨 base64 全文反复扫描。
- 复发：同日清理另一份 127MB HTML 时，预览命令再次对全量 base64 做正则清洗，运行过慢后主动终止；随后改为只在中文关键字附近截取小片段并按 DOM 字面量边界处理。
- 状态：open

- 再犯（由 2026-08-07_large_html_embed_timeout.md 合并，2026-08-11）

- 再犯（由 2026-08-07_regex_over_embedded_html_timeout.md 合并，2026-08-11）

- 再犯（由 2026-08-10_large_html_regex_count_timeout.md 合并，2026-08-11）

- 再犯（由 2026-08-10_regex_heading_scan_timed_out_on_large_self_contained_html.md 合并，2026-08-11）

- 再犯（由 2026-08-10_selfcontained_html_regex_timeout.md 合并，2026-08-11）
