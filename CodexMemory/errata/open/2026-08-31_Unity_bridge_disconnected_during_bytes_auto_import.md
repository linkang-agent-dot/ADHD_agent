# Unity bridge disconnected during bytes auto-import

- 日期：2026-08-31
- 现象：AssetDatabase.Refresh call hit WinError 10061 immediately after copying ProtoGen bytes.
- 根因：Unity auto-import started a domain reload before the explicit Refresh request reached the bridge.
- 处理：Treat as reload window, poll the same bridge until ping and isCompiling=false recover; do not restart the Editor or repeat writes.
- 状态：已修正

- 再犯 2026-12-16：复用 R12_Fix1 的 QA 初始化时，旧脚本顶层自动跑同步截图，触发了本轮禁止的 ReadPixels。
