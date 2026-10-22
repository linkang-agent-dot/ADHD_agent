# Headless Chrome file URL query parameter parsing on Windows

- 日期：2026-08-12
- 任务：批量渲染川西短假每日分享图
- 现象：file URL 后追加 ?card=a2 时，Chrome 命令行将 =a2 解析为独立网址，截图得到 DNS_PROBE_STARTED 错误页。
- 根因：Windows 下 headless Chrome 对 file URL 与查询参数组合的命令行解析不稳定，纯英文路径仍不能规避。
- 处理：为每个状态复制独立的 card-a1.html 等文件，由 pathname 解析状态，不再依赖 query；重新渲染并用 view_image 与文件大小验收。
- 状态：已修正

- 再犯 2026-08-13：最终单文件加 cache-busting query 后 headless Chrome 命令返回成功且图片有体积，但实际查看只有背景黑屏
