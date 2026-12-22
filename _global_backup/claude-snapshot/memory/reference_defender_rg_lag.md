---
name: reference_defender_rg_lag
description: 电脑卡/Antimalware(MsMpEng)占CPU高/rg.exe 的诊断结论与处理法
metadata:
  node_type: memory
  type: reference
  originSessionId: d9d04b2e-5465-4c6c-af89-0ce45dbd5a3a
  modified: 2026-09-23T08:33:18.225Z
---

2026-09-23 诊断：MsMpEng 单进程 31-48% CPU、655MB，**不是计划扫描**（Defender Operational 日志当天仅一次快速扫描且被中止），是**实时扫描**被大量文件读触发。

- 主要触发者 = rg.exe（ripgrep：Claude Code Grep / VS Code 搜索 / Copilot 插件都带）——一次扫几万文件，Defender 逐个扫。rg 是短命进程，查的时候常已退出。
- 放大因素：cc 在家目录 `C:\Users\linkang` 起 → Grep 扫整个家目录。
- 处理：①管理员 PowerShell `Add-MpPreference -ExclusionProcess rg.exe,git.exe,node.exe,Unity.exe,python.exe` + `-ExclusionPath C:\x3-project,C:\ADHD_agent,%USERPROFILE%\.claude`；非管理员连排除项都看不到（"Must be an administrator"）；公司 Endpoint Protection 管控，可能要找 IT。②cc 在项目目录起。③VS Code `search.exclude` 排除 Library/node_modules/ProtoGen。
- 快速诊断命令：`Get-Counter '\Process(MsMpEng)\% Processor Time'` + `Get-MpComputerStatus` + `Get-WinEvent -LogName 'Microsoft-Windows-Windows Defender/Operational' -MaxEvents 15`。

相关：[[reference_disk_migration_20260713]]

## 另一种「电脑卡」：内存换页（2026-10-09 实测，CPU 只有 2%）
- 判据先分清：CPU 低 + 卡顿 = 内存问题，不是 Defender。查 `Get-Counter '\Memory\Committed Bytes','\Memory\Commit Limit'`：已提交远超物理内存（当时 52.8GB / 物理 32GB）+ 「Memory Compression」进程 >1GB ⇒ 在大量换页。
- 当时大头：Unity(Play 中)4.1G · claude×8 2.9G · MuMu 模拟器 2.8G · ChatGPT 1.5G · 微信 1G · 本地服三进程 1.9G。
- 处置：先退 Unity Play；建议用户关 MuMu（最划算）、多余 claude 会话、ChatGPT。按进程名汇总：`Get-Process | Group-Object ProcessName | ...WorkingSet64 Sum`。
