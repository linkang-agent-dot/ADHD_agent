---
name: feedback_open_page_in_user_browser
description: 用户说「打开网页我看看」时，用 Start-Process 在默认浏览器开，别只在 Chrome 插件(MCP)的标签组里开
metadata:
  type: feedback
---
用户说「打开下网页我看看 / 再打开一下」时，用 `Start-Process "<url>"` 在用户默认浏览器里开一个新标签页。
**Why:** 10-26 OAP 网页累充：我在 claude-in-chrome 的 MCP 标签组里打开并滚到位，用户还是说「再打开一下」，说明那个标签组用户看不到/不在前台。
**How to apply:** 自动化操作照常用 MCP 标签页；交给用户看的那一下用 Start-Process。需要登录态的页面（如 pay2-beta 网页商城：角色ID+昵称）同时把登录信息告诉用户。相关 [[feedback_open_md_with_vscode]]。
