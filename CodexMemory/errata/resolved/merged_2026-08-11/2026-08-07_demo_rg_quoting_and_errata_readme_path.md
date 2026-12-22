# Demo 检索正则引号与 Errata README 路径

- 日期：2026-08-07
- 任务：为纪念卡 Demo 增加选卡入口
- 现象：在 PowerShell 命令字符串中拼接含双引号的复合 `rg` 正则，参数被截断并报 `unclosed group`；随后误读 `errata/open/README.md`，实际 README 位于 `errata/README.md`。
- 根因：复杂正则同时经过 JavaScript、PowerShell、ripgrep 三层引号解析；且沿用了错误的 README 子目录假设。
- 处理：改用 PowerShell `Select-String -SimpleMatch` 分项检索；Errata 格式读取固定路径 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 状态：open

- 再犯 2026-08-19：在PowerShell双引号参数中搜索含HTML双引号与正则分组，传给rg后模式被截断并报unclosed group

- 再犯 2026-10-29：rg -e Hide( 报 unclosed group，目标文件未被检索
