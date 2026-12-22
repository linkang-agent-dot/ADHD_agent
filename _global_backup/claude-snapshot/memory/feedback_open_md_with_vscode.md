---
name: feedback_open_md_with_vscode
description: 用户说"打开md文档"时直接用 VS Code(`code <path>`)打开；Start-Process 走默认关联在本机没弹出来，用户得再催一次
metadata:
  type: feedback
---

用户要看 .md 时直接跑 `code "<路径>"`（本机 PATH 里有 code），不要用 `Start-Process <md>`。

**Why:** 2026-09-24 用 Start-Process 开 12_数值方案.md，用户没看到窗口，回了一句"再开一下"；换成 code 才打开。
**How to apply:** 打开本地 md/txt/py 类文件一律 `code`；HTML 仍按 [[feedback_html_open_local_not_artifact]] 用浏览器本地打开。

**🔴 2026-10-08 更新（优先于上文）**：用户说「不用 vscode，就是走网页就行」⇒ 给用户**看**的方案/评估/清单默认做成网页（并进已有看板加页签，或单文件 HTML）在浏览器打开；md 只作为生成真源。只有用户明确要编辑 md 时才用 code 打开。

- 补(11-16)：同一个案子的补充内容（如 SKU 清单）**并进该案子现有的交付网页**，别单独再开一个网页（用户：「跟2.2放一起就行，不要单独做网页」）。
