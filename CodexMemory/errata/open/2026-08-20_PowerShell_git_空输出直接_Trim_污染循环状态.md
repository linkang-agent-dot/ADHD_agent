# PowerShell git 空输出直接 Trim 污染循环状态

- 日期：2026-08-20
- 现象：盘点 detached worktree 时 git branch --show-current 返回空，直接 .Trim() 报错且循环变量沿用上一项
- 根因：未先把命令输出包成字符串/重置变量，空输出为 null
- 处理：每轮先置空变量并用 [string]::Join('', @(command)).Trim()；detached 明确标记
- 状态：已修正

- 再犯 2026-08-20：批量检查 detached worktree 时，git branch --show-current 返回空，直接调用 .Trim() 触发 null-valued expression

- 再犯 2026-08-20：扫描 detached worktree 时分支查询仍出现 null.Trim 异常

- 再犯 2026-08-21：git branch --show-current 在 detached HEAD 返回空，随后 .Trim() 抛 null-valued expression，且循环变量沿用上一项值
