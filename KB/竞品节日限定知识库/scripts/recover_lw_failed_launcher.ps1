$ErrorActionPreference='Stop'
$ownedProject='D:\CompetitorRender\LWCity_20261119'
$previewOut=Join-Path $ownedProject 'outputs'
$ownedBatches=@(Get-CimInstance Win32_Process -Filter "name='Unity.exe'" | Where-Object {$_.CommandLine -like '*-batchmode*' -and $_.CommandLine -like ('*'+$ownedProject+'*')})
if($ownedBatches.Count){throw 'Our Unity is still active; do not stop its waiting wrapper'}
$log=Get-Content -LiteralPath (Join-Path $previewOut 'android-original-build.log') -Raw
if($log -notmatch 'Scripts have compiler errors\.' -or $log -notmatch 'return code 1'){throw 'No explicit failed-compiler exit evidence'}
$wrapper=Get-CimInstance Win32_Process -Filter 'ProcessId=35004'
if($wrapper){
 if($wrapper.ParentProcessId -ne 92268 -or $wrapper.CommandLine -notmatch '-File C:\\ADHD_agent\\KB\\竞品节日限定知识库\\scripts\\run_local_lw_city_probe\.ps1$'){throw 'Wrapper ownership does not match the observed failed launch'}
 Stop-Process -Id 35004
}
# Compile failed before LwCityBuild.Build, so this run never set the NDK path.
# Do not restore a stale global preference snapshot while another window may be building.
$receipt=[ordered]@{at=(Get-Date -Format o);exitCode=1;state='failed_compilation';project=$ownedProject;wrapperStopped=35004;unityAlreadyExited=$true;ndkRestoreScope='no writes performed; Build method never ran; avoid clobbering another window';evidence='Unity log: Scripts have compiler errors; Application will terminate with return code 1'}
$receipt|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $previewOut 'android-process-result.json') -Encoding utf8
$receipt|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $previewOut 'failed-launch-wrapper-recovery.json') -Encoding utf8
$receipt|ConvertTo-Json -Compress
