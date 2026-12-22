# 计划任务 X3_Checkin10_Codex（2026-12-11 02:00）：跑夜间「Codex 开发 + Claude 验收」循环
$case = 'C:\ADHD_agent\KB\产出-数据分析\X3_节日持续付费含金量_r5a_三节对比_20261210'
New-Item -ItemType Directory -Force 'D:\X3Worktrees' | Out-Null
$env:PYTHONIOENCODING = 'utf-8'
& 'C:\Python314\python.exe' -X utf8 (Join-Path $case 'checkin10_overnight.py') *> (Join-Path $case 'overnight_stdout.log')
