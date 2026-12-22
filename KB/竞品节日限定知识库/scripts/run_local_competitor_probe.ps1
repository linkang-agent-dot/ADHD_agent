$ErrorActionPreference = 'Stop'
$previewProject = 'D:\CompetitorRender\LA_20261117'
$previewOut = Join-Path $previewProject 'outputs'
$unityExe = 'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Unity.exe'
$resolvedProject = [IO.Path]::GetFullPath($previewProject)
if (-not $resolvedProject.StartsWith('D:\CompetitorRender\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Project is outside the authorized D: directory' }
if (-not (Test-Path -LiteralPath $unityExe)) { throw 'Verified Unity executable is unavailable' }
$os = Get-CimInstance Win32_OperatingSystem
$freeGiB = $os.FreePhysicalMemory / 1MB
$batches = @(Get-CimInstance Win32_Process -Filter "name='Unity.exe'" | Where-Object { $_.CommandLine -match '(?i)(^|\s)-batchmode(\s|$)' })
$guard = [ordered]@{ at=(Get-Date -Format o); freeGiB=$freeGiB; minimumGiB=3; otherBatchCount=$batches.Count; launched=$false; project=$resolvedProject; nographics=$true }
$guard | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $previewOut 'launch-guard.json') -Encoding utf8
if ($freeGiB -lt 3) { Write-Output ('BLOCKED memory {0:N3} GiB < 3 GiB; Unity not started' -f $freeGiB); exit 3 }
if ($batches.Count -gt 0) { Write-Output 'BLOCKED another Unity batchmode is running; Unity not started'; exit 3 }
$env:SKIN_PREVIEW_MANIFEST = 'D:\gamelab_cache\la_display_awm_20261117\manifest.json'
$env:SKIN_PREVIEW_OUT = $previewOut
$env:TEMP = Join-Path $previewProject 'Temp'
$env:TMP = $env:TEMP
$env:UPM_CACHE_ROOT = Join-Path $previewProject 'PackageCache'
$env:UPM_NPM_CACHE_PATH = Join-Path $previewProject 'PackageCache\npm'
$env:UPM_GIT_CACHE_PATH = Join-Path $previewProject 'PackageCache\git'
New-Item -ItemType Directory -Path $env:TEMP -Force | Out-Null
$arguments = @('-batchmode','-nographics','-quit','-noUpm','-projectPath',('"{0}"' -f $resolvedProject),'-executeMethod','GameAppearanceProbe.Run','-logFile',('"{0}"' -f (Join-Path $previewOut 'original-prefab-probe.log')))
$guard.launched=$true
$guard | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $previewOut 'launch-guard.json') -Encoding utf8
$process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait
$result = [ordered]@{ at=(Get-Date -Format o); pid=$process.Id; exitCode=$process.ExitCode; project=$resolvedProject; log=(Join-Path $previewOut 'original-prefab-probe.log'); gui=$false }
$result | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $previewOut 'process-result.json') -Encoding utf8
Write-Output ($result | ConvertTo-Json -Compress)
exit $process.ExitCode
