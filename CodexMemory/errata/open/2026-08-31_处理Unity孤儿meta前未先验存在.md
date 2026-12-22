# 处理Unity孤儿meta前未先验存在

- 日期：2026-08-31
- 现象：Editor.log 曾报孤儿 meta，但执行 Move-Item 前直接 Resolve-Path，文件已被 Unity 自动清走，命令因源不存在失败。
- 根因：把日志里的瞬时状态当成当前文件系统状态，未遵守 Test-Path/read-before-mutate。
- 处理：后续对 Unity 自动维护的 meta 一律先 Test-Path；不存在即视为已自愈，只重跑编译验证。
- 状态：已修正

- 再犯 2026-09-01：Copy-Item 到交付工作树 HeroSupremeSet 目录失败，目标父目录不存在
