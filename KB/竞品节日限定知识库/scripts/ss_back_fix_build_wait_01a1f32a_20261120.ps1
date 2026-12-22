$ErrorActionPreference='Stop'
$taskProject='E:\CompetitorRender\SSBack_01a1f32a_20261120\UnityProjectSortingR4'
$taskOut=Join-Path $taskProject 'outputs'
$taskLauncher='E:\CompetitorRender\SSBack_01a1f32a_20261120\build_ss_sorting_r4.ps1'
$activeBatch=@(Get-CimInstance Win32_Process -Filter "name='Unity.exe'" | Where-Object { $_.CommandLine -match '(?i)(^|\s)-batchmode(\s|$)' })
if($activeBatch.Count -ne 0){throw 'A batch Unity still exists; do not interrupt its supervisor'}
$before=Get-Content -LiteralPath (Join-Path $taskOut 'ndk-preferences-before.json') -Raw | ConvertFrom-Json
$key=[Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Software\Unity Technologies\Unity Editor 5.x')
$current=@(foreach($name in $key.GetValueNames()){if($name -match '^(AndroidNdkRootR23B|NdkUseEmbedded)_h'){[pscustomobject]@{Name=$name;Value=$key.GetValue($name);Kind=$key.GetValueKind($name).ToString()}}})
$key.Close()
if(($before | Sort-Object Name | ConvertTo-Json -Compress) -ne ($current | Sort-Object Name | ConvertTo-Json -Compress)){throw 'NDK preferences differ; do not interrupt supervisor'}
$supervisor=Get-CimInstance Win32_Process -Filter 'ProcessId=12872'
if($null -eq $supervisor -or $supervisor.CommandLine -notmatch '-NoProfile -File E:\\CompetitorRender\\SSBack_01a1f32a_20261120\\build_ss_sorting_r4.ps1$'){throw 'Own exact supervisor PID no longer matches'}
$archive=Join-Path $taskOut 'attempt_1103_D_guard'
if(Test-Path -LiteralPath $archive){throw 'Archive already exists'}
New-Item -ItemType Directory -Path $archive | Out-Null
Get-ChildItem -LiteralPath $taskOut -File | Copy-Item -Destination $archive
$receipt=[ordered]@{at=(Get-Date -Format o);noBatchUnity=$true;ndkPreferencesUnchanged=$true;stoppedOwnSupervisorPid=12872;reason='Root Unity exited after D-space guard, but Start-Process -Wait supervises descendant process tree. Root exit log says code 1; no fabricated process exit record.';otherProcessesStopped=$false}
Stop-Process -Id 12872
$code=Get-Content -LiteralPath $taskLauncher -Raw
$old='$process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait'
$new='$process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru' + "`n" + '    $process.WaitForExit()' + "`n" + '    $process.Refresh()'
if($code.Split($old).Count -ne 2){throw 'Launcher anchor does not match once'}
$code.Replace($old,$new) | Set-Content -LiteralPath $taskLauncher -Encoding utf8
$receipt | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $archive 'supervisor_recovery.json') -Encoding utf8
$receipt | ConvertTo-Json -Compress
