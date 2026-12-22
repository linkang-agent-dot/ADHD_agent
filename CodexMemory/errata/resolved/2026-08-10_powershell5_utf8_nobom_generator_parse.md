# PowerShell 5 误读 UTF-8 无 BOM 生成脚本

- 日期：2026-08-10
- 任务：生成 X3 UI 静态可点击验收看板 v3
- 现象：用 `powershell -File` 执行包含中文的 UTF-8 无 BOM `.ps1` 时，中文被按系统代码页解码成乱码，并触发连锁语法错误。
- 根因：Windows PowerShell 5 对无 BOM 脚本的默认解码与脚本实际 UTF-8 编码不一致；脚本源码本身以 UTF-8 读取时结构正常。
- 处理：本轮改用已安装的 PowerShell 7 (`pwsh`) 执行；以后含中文的临时生成脚本优先使用 `pwsh`，若必须兼容 Windows PowerShell 5 则保存为 UTF-8 BOM。
- 状态：open

- 再犯 2026-08-13：build-final.ps1 中中文正则被 Windows PowerShell 5 按错误编码读取，regex 报括号不完整

- 复核：LESSONS 已收录，计入再犯（2026-08-14 周蒸馏）
