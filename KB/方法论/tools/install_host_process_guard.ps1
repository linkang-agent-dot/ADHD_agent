$ErrorActionPreference = 'Stop'
$taskName = 'HostRunawayProcessGuard'
$description = 'Local owner-only runaway signature guard (2026-11-06); 5-minute cadence; no generic CPU killing.'
$script = Join-Path $PSScriptRoot 'host_process_guard.py'
$pythonw = 'C:\Python314\pythonw.exe'
if (-not (Test-Path -LiteralPath $script) -or -not (Test-Path -LiteralPath $pythonw)) {
    throw 'Guard script or Python interpreter is missing.'
}
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing -and $existing.Description -ne $description) {
    throw 'A different task already uses this name; refusing to overwrite.'
}
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$action = New-ScheduledTaskAction -Execute $pythonw -Argument "-X utf8 `"$script`" --apply" -WorkingDirectory $PSScriptRoot
$repeat = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$logon = New-ScheduledTaskTrigger -AtLogOn -User $user
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Seconds 90) -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -Hidden
Register-ScheduledTask -TaskName $taskName -Description $description -Action $action -Trigger @($repeat, $logon) -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $taskName
$task = Get-ScheduledTask -TaskName $taskName
[pscustomobject]@{
    TaskName = $task.TaskName
    State = [string]$task.State
    Execute = $task.Actions[0].Execute
    Arguments = $task.Actions[0].Arguments
    Repeat = $task.Triggers[0].Repetition.Interval
    RunLevel = [string]$task.Principal.RunLevel
    Timeout = $task.Settings.ExecutionTimeLimit
} | ConvertTo-Json
