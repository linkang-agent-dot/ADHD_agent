param([switch]$StartNow)
$ErrorActionPreference = 'Stop'
$taskName = 'CodexThreeDriveSpaceGuard'
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonw = 'C:\Python314\pythonw.exe'
$worker = Join-Path $scriptRoot 'disk_space_guard.py'
if (-not (Test-Path -LiteralPath $pythonw)) { throw 'pythonw missing' }
if (-not (Test-Path -LiteralPath $worker)) { throw 'worker missing' }
$backup = 'C:\ADHD_agent\KB\_自动流水\磁盘清理\自动三盘\task-backups'
New-Item -ItemType Directory -Path $backup -Force | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
foreach ($oldName in @('ClaudeWorktreeAutoClean','CodexDailyWorktreeCleanup',$taskName)) {
    $old = Get-ScheduledTask -TaskName $oldName -ErrorAction SilentlyContinue
    if ($old) { Export-ScheduledTask -TaskName $oldName | Set-Content -LiteralPath (Join-Path $backup "$oldName-$stamp.xml") -Encoding utf8 }
}
$action = New-ScheduledTaskAction -Execute $pythonw -Argument ('"' + $worker + '" --execute') -WorkingDirectory $scriptRoot
$next = (Get-Date).Date.AddHours((Get-Date).Hour + 1).AddMinutes(30)
$hourly = New-ScheduledTaskTrigger -Once -At $next -RepetitionInterval (New-TimeSpan -Hours 1)
$logon = New-ScheduledTaskTrigger -AtLogOn -User ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 45)
$principal = New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger @($hourly,$logon) -Settings $settings -Principal $principal -Description 'Monitor C/D/E hourly. Low-space cleanup only: old reproducible exports, fixed caches, clean merged idle worktrees with verified recovery copies. Never delete branches, WIP, original backups, media, Unity Library or Git history.' -Force | Out-Null
foreach ($oldName in @('ClaudeWorktreeAutoClean','CodexDailyWorktreeCleanup')) {
    if (Get-ScheduledTask -TaskName $oldName -ErrorAction SilentlyContinue) { Disable-ScheduledTask -TaskName $oldName | Out-Null }
}
if ($StartNow) { Start-ScheduledTask -TaskName $taskName }
Get-ScheduledTask -TaskName $taskName | Select-Object TaskName,State,@{n='Enabled';e={$_.Settings.Enabled}},@{n='Execute';e={$_.Actions.Execute}},@{n='Arguments';e={$_.Actions.Arguments}}
Get-ScheduledTaskInfo -TaskName $taskName | Select-Object NextRunTime,LastRunTime,LastTaskResult
