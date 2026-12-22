# disk_watch_sonnet.ps1 — 磁盘空间 + worktree 卫生监控（Claude Sonnet 无头跑）
# 计划任务 ClaudeDiskWatchSonnet 每 2 小时调一次。规则写死在 disk_watch_sonnet_prompt.md + disk_watch_helper.py。
# 用法：
#   powershell -NoProfile -ExecutionPolicy Bypass -File disk_watch_sonnet.ps1            # 正式
#   powershell -NoProfile -ExecutionPolicy Bypass -File disk_watch_sonnet.ps1 -Dry       # DRY=1，只报告不执行
#   加 -NoSend 不发钉钉（只落盘），调试用
# 坑：prompt 走 claude.exe 的 stdin 并显式写 UTF-8 字节（不经 PowerShell 管道转码，也不经 .cmd 解析引号）；
#     --no-session-persistence 防止会话 jsonl 里的路径被 disk_cleanup 当成「活跃会话提到」而保护；
#     X3_HEADLESS_LOOP=1 + Stop hook 置空，防收工自检顶掉输出；--permission-mode dontAsk 只放行白名单命令。
param([switch]$Dry, [switch]$NoSend)

$ErrorActionPreference = 'Continue'
$utf8 = New-Object System.Text.UTF8Encoding($false)
[Console]::OutputEncoding = $utf8
$OutputEncoding = $utf8

$Tools   = 'C:\ADHD_agent\KB\方法论\tools'
$LogDir  = 'C:\ADHD_agent\KB\_自动流水\磁盘清理'
$Claude  = Join-Path $env:APPDATA 'npm\node_modules\@anthropic-ai\claude-code\bin\claude.exe'
$Python  = 'C:\Python314\python.exe'
$now     = Get-Date
$day     = $now.ToString('yyyyMMdd')
$mode    = if ($Dry) { 'DRY' } else { '正式' }
$DayLog  = Join-Path $LogDir "disk_watch_sonnet_$day.md"
$RawOut  = Join-Path $LogDir 'disk_watch_sonnet_last_raw.txt'
$Settings = Join-Path $LogDir 'disk_watch_sonnet_settings.json'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
[IO.File]::WriteAllText($Settings, '{"hooks":{"Stop":[]}}', $utf8)

function Add-DayLog([string]$text) { [IO.File]::AppendAllText($DayLog, $text + "`n", $utf8) }

# ---- 组 prompt
$promptBody = [IO.File]::ReadAllText((Join-Path $Tools 'disk_watch_sonnet_prompt.md'), $utf8)
$dryFlag = if ($Dry) { '1' } else { '0' }
$prompt = "DRY=$dryFlag`n当前时间 $($now.ToString('yyyy-MM-dd HH:mm'))，模式：$mode。`n`n" + $promptBody

# ---- 调 claude.exe（stdin 喂 UTF-8 字节）
$allowed = @(
  '"Bash(python -X utf8 x3_unity_lease.py status)"',
  '"Bash(python -X utf8 disk_cleanup.py scan)"',
  '"Bash(python -X utf8 disk_watch_helper.py:*)"',
  '"Read"'
) -join ' '
$claudeArgs = "-p --model sonnet --output-format text --no-session-persistence --permission-mode dontAsk " +
        "--settings `"$Settings`" --allowedTools $allowed"

$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $Claude
$psi.Arguments = $claudeArgs
$psi.WorkingDirectory = $Tools
$psi.UseShellExecute = $false
$psi.CreateNoWindow = $true
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.StandardOutputEncoding = $utf8
$psi.StandardErrorEncoding = $utf8
$psi.EnvironmentVariables['X3_HEADLESS_LOOP'] = '1'
$psi.EnvironmentVariables['DISK_WATCH_DRY'] = $dryFlag
$psi.EnvironmentVariables['PYTHONIOENCODING'] = 'utf-8'

$t0 = Get-Date
$p = [System.Diagnostics.Process]::Start($psi)
$outTask = $p.StandardOutput.ReadToEndAsync()
$errTask = $p.StandardError.ReadToEndAsync()
$bytes = $utf8.GetBytes($prompt)
$p.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
$p.StandardInput.BaseStream.Flush()
$p.StandardInput.Close()
if (-not $p.WaitForExit(50 * 60 * 1000)) { try { $p.Kill() } catch {} ; $timedOut = $true } else { $timedOut = $false }
$p.WaitForExit()
$stdout = $outTask.Result
$stderr = $errTask.Result
$code = $p.ExitCode
$secs = [int]((Get-Date) - $t0).TotalSeconds
[IO.File]::WriteAllText($RawOut, "mode=$mode exit=$code timeout=$timedOut secs=$secs`n---STDOUT---`n$stdout`n---STDERR---`n$stderr", $utf8)

# ---- 解析
$report = $null; $notify = $false
$m = [regex]::Match($stdout, '<<<REPORT\s*(.*?)\s*REPORT>>>', 'Singleline')
if ($m.Success) { $report = $m.Groups[1].Value.Trim() }
if ($stdout -match 'NOTIFY:\s*yes') { $notify = $true }

# 外层兜底：自己量三盘，任一 <15G 一定通知（不全信模型）
$low = @()
foreach ($d in 'C', 'D', 'E') {
  $f = (Get-PSDrive $d -ErrorAction SilentlyContinue).Free
  if ($f -ne $null -and ($f / 1GB) -lt 15) { $low += ('{0}:{1:N1}G' -f $d, ($f / 1GB)) }
}
if ($low.Count -gt 0) { $notify = $true }

$stamp = $now.ToString('HH:mm')
if (-not $report) {
  $tail = if ($stdout.Length -gt 600) { $stdout.Substring($stdout.Length - 600) } else { $stdout }
  Add-DayLog "`n## $stamp（$mode）运行失败：exit=$code timeout=$timedOut 用时 ${secs}s，没解析到 REPORT 块`n低于15G：$($low -join ' ')`n``````n$tail`n$stderr`n``````"
  if ($low -match ':\d(\.\d)?G' -and -not $NoSend) {   # 有盘 <10G（一位数）时发一句话兜底
    $tmp = Join-Path $env:TEMP "disk_watch_fail_$day.md"
    [IO.File]::WriteAllText($tmp, "# 磁盘监控本轮失败`n三盘低于15G：$($low -join ' ')`nSonnet 没出报告（exit=$code），原始输出见 $RawOut", $utf8)
    & $Python -X utf8 (Join-Path $Tools 'x3_dingtalk_report.py') $tmp --title '磁盘监控本轮失败' | Out-Null
  }
  exit 1
}

Add-DayLog "`n---`n$report`n`n<sub>exit=$code 用时 ${secs}s NOTIFY=$notify</sub>"

if ($notify -and -not $NoSend) {
  $tmp = Join-Path $env:TEMP "disk_watch_report_$day.md"
  [IO.File]::WriteAllText($tmp, $report + "`n`n完整日志：$DayLog", $utf8)
  $title = if ($Dry) { '磁盘监控（DRY）' } else { '磁盘监控' }
  & $Python -X utf8 (Join-Path $Tools 'x3_dingtalk_report.py') $tmp --title $title | Out-Null
  Add-DayLog "<sub>钉钉发送 exit=$LASTEXITCODE</sub>"
}
Write-Output "done mode=$mode exit=$code secs=$secs notify=$notify"
exit 0
