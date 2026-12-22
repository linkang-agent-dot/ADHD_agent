# PowerShell 内联 Node 正则引号冲突与 errata README 路径误判

- 日期：2026-08-10
- 任务：X3 9 月英雄品质三功能 Demo v4 静态验收
- 现象：把含单双引号的 JavaScript 正则直接嵌入 PowerShell 命令后，PowerShell 提前解析并报 `Unexpected token ')'`；随后误把 errata 说明文件定位到 `errata/open/README.md`，实际文件在 `errata/README.md`。Chrome 无头截图命令又出现进程已输出“写入成功”，紧随其后的 `Get-Item` 却先执行并报文件不存在的竞争条件；探测本机 Playwright 包时以 exit 1 返回未安装。
- 根因：多层 shell 引号边界不可靠；未先用文件检索确认 README 的真实位置；浏览器进程截图落盘与 PowerShell 后续读取之间存在异步竞态。
- 处理：改为用 `apply_patch` 新建独立 Node 校验脚本，再从 PowerShell 传文件路径执行；README 路径已通过 `rg --files` 校正；截图验证改为在后续独立命令中读取产物，不把生成与存在性检查绑在同一调用里；不额外安装 Playwright，沿用 Chrome 无头截图与独立 UX checker。
- 状态：open

## 2026-08-10 复发

- 场景：验收 `X3_9月英雄品质_UI出图验收看板.html` 时，再次把含字符类的 Node 正则内联进 PowerShell，触发 `Missing type name after '['`。
- 纠正：本轮不再用 PowerShell 包裹内联正则；改为浏览器真实渲染验证，并将后续通用 HTML 语法检查固化为独立脚本后调用。

- 再犯 2026-08-13：Page.evaluate SyntaxError Unexpected token )
