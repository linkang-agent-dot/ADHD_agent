# Browser tab navigate 方法误用

- 日期：2026-08-07
- 任务：刷新纪念卡本地 Demo 做交互验证
- 现象：调用 `demoTab.playwright.navigate(...)` 报 `navigate is not a function`。
- 根因：把浏览器 tab 导航接口误记成 playwright 子对象方法。
- 处理：本地同 URL 刷新改用页面 `location.reload()` / 已支持的 tab API；后续导航前以浏览器文档中的真实签名为准。
- 状态：open
