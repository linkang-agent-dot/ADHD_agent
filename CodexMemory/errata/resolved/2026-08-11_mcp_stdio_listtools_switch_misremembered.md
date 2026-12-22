# MCP stdio helper 的 ListTools 参数记错

- 日期：2026-08-11
- 任务：纪念卡 UI-01 HTML-to-Prefab 接入验收
- 现象：调用 `mcp_stdio_call.ps1 -Operation ListTools` 时脚本报错，要求指定 `-ListTools`、`-Resource` 或 `-Tool`。
- 根因：把脚本的 switch 参数误记成统一的 `-Operation` 枚举参数，没有先看脚本参数定义。
- 处理：改用 `-ListTools`；后续调用自建 helper 前先执行 `Get-Help <script> -Full` 或读取 param block。
- 状态：已修正

- 复核：已提炼进 LESSONS 新规则（2026-08-14 周蒸馏）
