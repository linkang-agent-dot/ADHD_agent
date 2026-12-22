$ErrorActionPreference='Stop'
$me=[Security.Principal.WindowsIdentity]::GetCurrent().Name
if ((Get-TimeZone).Id -ne 'China Standard Time'){ throw 'Timezone mismatch' }
$base=$PSScriptRoot
$exe='C:\Python314\pythonw.exe'
$owner=New-ScheduledTaskPrincipal -UserId $me -LogonType Interactive -RunLevel Limited
$tomorrow=(Get-Date).Date.AddDays(1)
$jobs=@(
 @('check',@('00:00'),225),
 @('repair',@('04:00'),113),
 @('watch',@('03:50','06:10'),8),
 @('feedback',@('10:30','14:30','19:30'),115),
 @('preflight',@('23:25'),12)
)
foreach ($row in $jobs){
 $key=$row[0]
 $triggers=foreach ($clock in $row[1]){
   $at=$tomorrow.Add([timespan]::Parse($clock))
   if ($key -eq 'preflight') { $at=$at.AddDays(-1);if ($at -le (Get-Date)){$at=$at.AddDays(1)} }
   if ($key -eq 'feedback') {New-ScheduledTaskTrigger -Weekly -DaysOfWeek Saturday,Sunday -At $at}
   else {New-ScheduledTaskTrigger -Daily -At $at}
 }
 $act=New-ScheduledTaskAction -Execute $exe -Argument ('-X utf8 "'+(Join-Path $base 'night.py')+'" '+$key) -WorkingDirectory $base
 $settings=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes $row[2]) -WakeToRun
 $task='X3Night-'+$key
 $existing=Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue
 if($existing -and $existing.Actions.WorkingDirectory -ne $base){throw "Task name already taken: $task"}
 Register-ScheduledTask -TaskName $task -Action $act -Trigger $triggers -Principal $owner -Settings $settings -Description ('X3 DF / AWM Beijing time - '+$key) -Force|Out-Null
 Get-ScheduledTaskInfo -TaskName $task|Select-Object TaskName,NextRunTime
}
