# Browser tabs.open 方法误用

- 日期：2026-08-07
- 任务：重新打开更新后的纪念卡 Demo
- 现象：调用 `browser.tabs.open({url})` 报 `open is not a function`。
- 根因：浏览器运行时的新标签接口名是 `tabs.new`，不是 `tabs.open`；现有 tab 本身也提供 `goto/reload`。
- 处理：先用只读 `typeof` 确认接口，再用现有 `demoTab.goto(url)` 刷新同一交付标签页。
- 状态：open
