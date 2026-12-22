# X3 前期服钓鱼日报 · 每天 09:20 计划任务（ClaudeX3EarlyFishingMonitor）调用。只读数仓 + git show origin/master。
$ErrorActionPreference = 'Stop'
$utf8 = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = $utf8
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONUTF8 = '1'
if (-not $env:DATAIN_API_KEY) {
    $env:DATAIN_API_KEY = [Environment]::GetEnvironmentVariable('DATAIN_API_KEY', 'User')
}
$log = Join-Path $env:USERPROFILE "_x3_early_fishing_log.txt"
"Started $(Get-Date -Format o)" | Out-File -LiteralPath $log -Encoding utf8
$script = Join-Path $PSScriptRoot 'x3_early_fishing_daily.py'
$rc = 1
for ($attempt = 1; $attempt -le 2; $attempt++) {
    "Attempt $attempt; $(Get-Date -Format o)" | Out-File -LiteralPath $log -Append -Encoding utf8
    & python -X utf8 -u $script 2>&1 | Out-File -LiteralPath $log -Append -Encoding utf8
    $rc = $LASTEXITCODE
    if ($rc -eq 0) { break }
    if ($attempt -lt 2) { Start-Sleep -Seconds 60 }
}
"Finished $(Get-Date -Format o); exit=$rc" | Out-File -LiteralPath $log -Append -Encoding utf8
exit $rc
