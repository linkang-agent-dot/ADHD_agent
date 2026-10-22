# rg 多根检索包含不存在路径导致非零退出

- 日期：2026-08-10
- 任务：检索凌霜至尊视频参考
- 现象：一次 `rg --files` 同时传入 KB、客户端和不存在的 `.Codex\projects\...\memory` 路径；虽然返回了大量有效结果，命令仍以 exit 1 结束。
- 根因：未在多根检索前验证可选 memory 根目录是否存在。
- 处理：后续 PowerShell 多根检索先用 `Test-Path` 过滤存在路径，或分别检索，避免有效结果被不存在路径污染为失败。
- 复发：2026-08-10 复盘凌霜互动视频时再次把不存在的 `.Codex\projects\...\memory` 与有效 KB 根一起交给 `rg --files`，随后又用同一不存在目录执行 `Get-ChildItem`，两次均造成整体 exit 1。已改为只读取已确认存在的 `.claude\projects\...\memory`，后续先构造并过滤 `$existingRoots`。
- 状态：open
