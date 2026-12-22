# X3 黑五日报 · 每天 09:00 计划任务（ClaudeX3FestivalMonitor）调用。报 UTC 昨天完整日。
# Shared entry: -Realtime runs UTC today; default runs --yesterday. Use pwsh.
param([switch]$Realtime)

$ErrorActionPreference = 'Stop'
$utf8 = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = $utf8
$OutputEncoding = $utf8
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONUTF8 = '1'
$env:PYTHONUNBUFFERED = '1'
if (-not $env:DATAIN_API_KEY) {
    $env:DATAIN_API_KEY = [Environment]::GetEnvironmentVariable('DATAIN_API_KEY', 'User')
}

$mode = if ($Realtime) { 'hourly' } else { 'daily' }
$log = Join-Path $env:USERPROFILE "_x3_blackfriday_${mode}_log.txt"
"Started $(Get-Date -Format o); mode=$mode" | Out-File -LiteralPath $log -Encoding utf8
if (-not $env:DATAIN_API_KEY) {
    'ERROR: DATAIN_API_KEY is missing from process and user environment.' | Out-File -LiteralPath $log -Append -Encoding utf8
    exit 1
}

git -C C:\x3-project fetch -q origin dev_festival 2>&1 | Out-File -LiteralPath $log -Append -Encoding utf8
if ($LASTEXITCODE -ne 0) {
    'ERROR: configuration fetch failed; report was not replaced.' | Out-File -LiteralPath $log -Append -Encoding utf8
    exit 1
}

$reportScript = Join-Path $PSScriptRoot 'x3_blackfriday_daily.py'
$reportArgs = @('-X', 'utf8', '-u', $reportScript)
if (-not $Realtime) { $reportArgs += '--yesterday' }
$reportExit = 1
for ($attempt = 1; $attempt -le 2; $attempt++) {
    "Attempt $attempt; $(Get-Date -Format o)" | Out-File -LiteralPath $log -Append -Encoding utf8
    & python @reportArgs 2>&1 | Out-File -LiteralPath $log -Append -Encoding utf8
    $reportExit = $LASTEXITCODE
    if ($reportExit -eq 0) { break }
    "Report failed; exit=$reportExit" | Out-File -LiteralPath $log -Append -Encoding utf8
    if ($attempt -lt 2) { Start-Sleep -Seconds 5 }
}
"Finished $(Get-Date -Format o); exit=$reportExit" | Out-File -LiteralPath $log -Append -Encoding utf8
exit $reportExit
