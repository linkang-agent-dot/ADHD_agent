# 浏览器 evaluate 隔离环境误用 fetch

- 日期：2026-08-12
- 现象：在 GRFal 页面用 tab.playwright.evaluate 调 fetch 读取 /api/outputs 时抛出 TypeError: fetch is not a function。
- 根因：未遵守浏览器文档中“不要假定页面隔离作用域存在全局 helper”的约束，把页面 evaluate 当成完整浏览器 JS 环境。
- 处理：停止在 evaluate 内发网络请求；改用页面已渲染 DOM、可见下载按钮和页面资源路径完成精确映射，或使用服务端 API 的已授权客户端。状态：已修正。
- 状态：open

- 再犯 2026-08-20：在页面只读 evaluate 内调用 encodeURIComponent 触发 TypeError

- 再犯 2026-11-20：默认宿主取源作业running时连续调用fetch，返回no outputs。

- 再犯 2026-11-20：直接读取未发现的fx1595_fetch_submit脚本失败。
