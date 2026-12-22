$ErrorActionPreference = 'Stop'
$taskRoot = $PSScriptRoot
$previewOut = Join-Path $taskRoot 'out'
$previewProject = Join-Path $taskRoot '_UnityProject'
$unityExe = $env:AWM_CAP_UNITY
if (-not $unityExe -or -not (Test-Path -LiteralPath $unityExe)) { throw 'AWM unity capability executable is unavailable' }
New-Item -ItemType Directory -Force -Path $previewOut | Out-Null
if (-not (Test-Path -LiteralPath (Join-Path $previewProject 'ProjectSettings/ProjectVersion.txt'))) {
    $createArgs = @('-batchmode', '-quit', '-createProject', ('"{0}"' -f $previewProject), '-logFile', ('"{0}"' -f (Join-Path $previewOut 'create-project.log')))
    $createProcess = Start-Process -FilePath $unityExe -ArgumentList $createArgs -WindowStyle Hidden -Wait -PassThru
    if ($createProcess.ExitCode -ne 0) { throw "Remote project creation failed: $($createProcess.ExitCode)" }
}
$packagesFile = Join-Path $previewProject 'Packages/manifest.json'
$packages = Get-Content -LiteralPath $packagesFile -Raw | ConvertFrom-Json
$packages.dependencies | Add-Member -MemberType NoteProperty -Name 'com.unity.timeline' -Value '1.7.7' -Force
$packages | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $packagesFile -Encoding UTF8
$editorFolder = Join-Path $previewProject 'Assets/Editor'
New-Item -ItemType Directory -Force -Path $editorFolder | Out-Null
Copy-Item -LiteralPath (Join-Path $taskRoot 'EditorSource/GameAppearanceProbe.cs') -Destination $editorFolder -Force
$env:SKIN_PREVIEW_MANIFEST = Join-Path $taskRoot 'manifest.json'
$env:SKIN_PREVIEW_OUT = $previewOut
$probeArgs = @('-batchmode', '-quit', '-projectPath', ('"{0}"' -f $previewProject), '-executeMethod', 'GameAppearanceProbe.Run', '-logFile', ('"{0}"' -f (Join-Path $previewOut 'prefab-probe.log')))
$probeProcess = Start-Process -FilePath $unityExe -ArgumentList $probeArgs -WindowStyle Hidden -Wait -PassThru
if ($probeProcess.ExitCode -ne 0) { throw "Original prefab probe failed: $($probeProcess.ExitCode)" }
if (-not (Test-Path -LiteralPath (Join-Path $previewOut 'prefab_compatibility.json'))) { throw 'Unity returned without writing the probe report' }
Write-Output 'Original-prefab compatibility probe completed; full game presentation still needs validation.'
