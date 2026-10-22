# 浏览器页签导航 API 与 errata README 路径误判

- 日期：2026-08-07
- 任务：验证纪念卡反馈闭环 HTML 的新版六级标签与 NEXT 链路
- 现象：已 claim 的 tab 上调用 `tab.playwright.goto()` 报不存在；随后把错误库说明文件误判为 `errata/open/README.md`，实际位于 `errata/README.md`。
- 根因：凭经验猜测接口和目录层级，没有先读取既有 browser documentation/实际目录。
- 处理：改用 Tab 级 `tab.goto()` / `tab.reload()`；先用 `rg --files` 定位说明文件。浏览器复测确认页面加载、NEXT 跳转与 console 均正常。
- 状态：resolved
