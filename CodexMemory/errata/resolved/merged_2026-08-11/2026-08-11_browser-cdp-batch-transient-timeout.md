# 浏览器长批次截图与 evaluate 存在瞬时 CDP 超时

- 日期：2026-08-11
- 任务：连续截取并测量 20 张本地 HTML 景点卡
- 现象：长循环中的 `Page.captureScreenshot` 或 `Runtime.evaluate` 偶发 5 秒级内部超时，但循环此前的文件或数组进度已经保留。
- 根因：浏览器单条 CDP 命令有独立短超时，外层 Node REPL 的 120 秒 timeout 不能覆盖它。
- 处理：批次循环使用持久变量保存进度；出错后先检查已完成数量与当前 URL，只补做未完成项，并在重试前短暂等待。最终 20/20 文件与边界数据完整。
- 状态：已修正

- 再犯 2026-08-18：点击Submit merge request后浏览器控制等待Runtime.evaluate超时，若盲目重试可能重复建MR

- 再犯 2026-08-20：打开 B 站视频并读取页面状态时 Page.getFrameTree 在 3 秒内超时

- 再犯 2026-08-31：滚动福利区并截图的Node REPL调用连续运行超过时限后kernel reset
