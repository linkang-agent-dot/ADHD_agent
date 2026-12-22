# X3 黑五日报 · 每天 09:00 计划任务（ClaudeX3FestivalMonitor）调用。报 UTC 昨天完整日。
# 先 fetch dev_festival（脚本只 git show 不 fetch），再跑 x3_blackfriday_daily.py --yesterday。
$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
$log = 'C:\Users\linkang\_x3_blackfriday_daily_log.txt'
"==== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ====" | Out-File $log -Encoding utf8
git -C C:\x3-project fetch -q origin dev_festival 2>&1 | Out-File $log -Append -Encoding utf8
python C:\ADHD_agent\skills\x3-festival-monitor\x3_blackfriday_daily.py --yesterday 2>&1 | Out-File $log -Append -Encoding utf8
exit $LASTEXITCODE
