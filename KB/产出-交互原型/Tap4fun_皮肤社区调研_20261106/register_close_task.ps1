$ErrorActionPreference = 'Stop'
$surveyRoot = $PSScriptRoot
$window = Get-Content -LiteralPath (Join-Path $surveyRoot 'survey-window.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$deadline = [DateTimeOffset]::Parse($window.closes_at)
$taskName = 'TavernLegendSkinSurvey-Close-' + $deadline.UtcDateTime.ToString('yyyyMMddHHmm')
$pythonPath = (Get-Command python.exe).Source
$pythonw = Join-Path (Split-Path -Parent $pythonPath) 'pythonw.exe'
if (-not (Test-Path -LiteralPath $pythonw)) { throw 'pythonw.exe is required for a hidden deadline task' }
$scriptPath = Join-Path $surveyRoot 'close_survey.py'
$statePath = Join-Path $surveyRoot 'forms-state.json'
$windowPath = Join-Path $surveyRoot 'survey-window.json'
$logPath = Join-Path $surveyRoot 'qa-window\production-close.json'
$arguments = '-X utf8 "' + $scriptPath + '" --state "' + $statePath + '" --window "' + $windowPath + '" --log "' + $logPath + '"'
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing -and (($existing.Actions.Execute -ne $pythonw) -or ($existing.Actions.Arguments -ne $arguments))) { throw 'Existing task ownership mismatch' }
$action = New-ScheduledTaskAction -Execute $pythonw -Argument $arguments -WorkingDirectory $surveyRoot
$trigger = New-ScheduledTaskTrigger -Once -At $deadline.LocalDateTime
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -RestartCount 6 -RestartInterval (New-TimeSpan -Minutes 5) -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description 'User-requested five-day Tavern Legend survey deadline; closes only this survey forms and preserves answers.' -Force | Out-Null
$duplicates = Get-ScheduledTask -TaskName 'TavernLegendSkinSurvey-Close-*' -ErrorAction SilentlyContinue | Where-Object { $_.TaskName -ne $taskName -and $_.Actions.Execute -eq $pythonw -and $_.Actions.Arguments -eq $arguments }
foreach ($duplicate in $duplicates) { Disable-ScheduledTask -TaskName $duplicate.TaskName | Out-Null }
$info = Get-ScheduledTaskInfo -TaskName $taskName
$deviation = ($info.NextRunTime.ToUniversalTime() - $deadline.UtcDateTime).TotalSeconds
$boundary = [DateTimeOffset]::Parse((Get-ScheduledTask -TaskName $taskName).Triggers.StartBoundary)
if ($boundary.UtcDateTime -ne $deadline.UtcDateTime -or [Math]::Abs($deviation) -gt 60) { throw 'Deadline task time mismatch' }
$result = [ordered]@{ task_name=$taskName; deadline_utc=$deadline.UtcDateTime.ToString('o'); next_run_local=$info.NextRunTime.ToString('o'); next_run_deviation_seconds=$deviation; state=(Get-ScheduledTask -TaskName $taskName).State.ToString(); log_path=$logPath; run_hidden=$true; start_when_available=$true; condition='Current Windows user session and Google network/auth must be available; late responses are excluded separately by the fixed UTC window.' }
$result | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $surveyRoot 'close-task.json') -Encoding UTF8
$result | ConvertTo-Json -Depth 5
