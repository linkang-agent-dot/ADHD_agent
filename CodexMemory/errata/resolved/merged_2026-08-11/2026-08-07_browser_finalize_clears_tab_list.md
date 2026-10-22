# Browser finalize 后 tab 列表为空

- 日期：2026-08-07
- 任务：继续收尾纪念卡 Demo 后刷新验证
- 现象：完成 `browser.tabs.finalize` 后，`browser.tabs.list()` 返回空，读取首项 URL 报 undefined。
- 根因：finalize 会清理可列出的临时标签，但原 tab 绑定可能仍可直接 reload；不能再从 list 取 URL。
- 处理：改用已有 `demoTab.reload()` 直接刷新；若绑定失效再重新建立标签。
- 状态：open
