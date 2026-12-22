# PowerShell Get-Process 空结果导致组合检查误报失败

- 日期：2026-08-06
- 任务：修改 X3 dev 马戏团寻宝玩家可见文案
- 现象：组合状态检查中 `Get-Process git -ErrorAction SilentlyContinue` 在无 git 进程时使整条 shell 命令以 exit 1 返回，尽管前面的 git status/branch 均成功。
- 根因：把“可为空”的进程探测放在组合命令末尾，PowerShell 将空目标视为非零退出状态。
- 处理：以后用 `Get-Process ... -ErrorAction SilentlyContinue | ...; exit 0`，或先赋值后显式输出，避免把“没有进程”当工具错误。
- 状态：open

- 再犯 2026-08-12：rg 命令尾部误加 -ErrorAction SilentlyContinue，导致解析为未知编码参数

- 再犯 2026-08-13：git status多路径命令使用Unix反斜杠续行，PowerShell解析失败

- 再犯 2026-08-14：探测 ImageMagick 时 Get-Command 未找到命令，shell 工具将 exit 1 视为失败

- 再犯 2026-08-14：Get-NetTCPConnection -OwningProcess 没有连接时 exit 1，被判为工具失败

- 再犯 2026-08-17：Get-Process git,ssh 无匹配进程时首个诊断命令返回非零，后续SSH与ls-remote证据未执行。

- 再犯 2026-08-20：在一条命令中嵌套 Get-CimInstance、Where-Object、Get-Process 和计算属性，命令无输出且 exit 1

- 再犯 2026-11-05：只读检查误将-ErrorAction SilentlyContinue传给rg，触发flag解析错误。

- 再犯 2026-11-09：把ErrorAction SilentlyContinue接在rg后，rg当作encoding短参数报错。

- 再犯 2026-12-04：只读探测拼成 Get-GetProcess，进程查询未执行
