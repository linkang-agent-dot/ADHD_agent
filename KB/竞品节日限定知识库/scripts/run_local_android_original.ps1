$ErrorActionPreference = 'Stop'
$previewProject = 'D:\CompetitorRender\LA_20261117'
$previewOut = Join-Path $previewProject 'outputs'
$unityExe = 'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Unity.exe'
$resolved = [IO.Path]::GetFullPath($previewProject)
if (-not $resolved.StartsWith('D:\CompetitorRender\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Project path is outside the authorized directory' }
$os = Get-CimInstance Win32_OperatingSystem
$batches = @(Get-CimInstance Win32_Process -Filter "name='Unity.exe'" | Where-Object { $_.CommandLine -match '(?i)(^|\s)-batchmode(\s|$)' })
$guard = [ordered]@{ at=(Get-Date -Format o); freeGiB=$os.FreePhysicalMemory/1MB; minimumGiB=3; otherBatchCount=$batches.Count; launched=$false; project=$resolved; nographics=$true }
$guard | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $previewOut 'android-launch-guard.json') -Encoding utf8
if ($guard.freeGiB -lt 3 -or $batches.Count -gt 0) { Write-Output ($guard | ConvertTo-Json -Compress); exit 3 }
$env:ORIGINAL_PREVIEW_SOURCE_MANIFEST = 'D:\gamelab_cache\la_display_awm_20261117\manifest.json'
$env:ORIGINAL_PREVIEW_APK = Join-Path $previewOut 'CompetitorOriginalPreview.apk'
$prepared=Get-Content -LiteralPath (Join-Path $previewOut 'android-prepared.json') -Raw | ConvertFrom-Json
$env:ORIGINAL_PREVIEW_APP_VERSION = switch($prepared.runtime_version){'v5'{'0.5.0'} 'v4'{'0.4.0'} 'v3'{'0.3.0'} 'v2'{'0.2.0'} default{'0.1.0'}}
$env:ORIGINAL_PREVIEW_APP_CODE = switch($prepared.runtime_version){'v5'{'5'} 'v4'{'4'} 'v3'{'3'} 'v2'{'2'} default{'1'}}
$env:ORIGINAL_PREVIEW_NDK = 'D:\tools\android-ndk-r23b'
if (-not (Test-Path -LiteralPath (Join-Path $env:ORIGINAL_PREVIEW_NDK 'source.properties'))) { throw 'Verified portable D: NDK is not ready' }
$env:TEMP = Join-Path $previewProject 'Temp'
$env:TMP = $env:TEMP
$env:GRADLE_USER_HOME = Join-Path $previewProject '.gradle'
$env:ANDROID_USER_HOME = Join-Path $previewProject '.android'
$env:ANDROID_SDK_ROOT = 'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data\PlaybackEngines\AndroidPlayer\SDK'
$env:ANDROID_HOME = $env:ANDROID_SDK_ROOT
$env:JAVA_HOME = 'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data\PlaybackEngines\AndroidPlayer\OpenJDK'
$env:UPM_CACHE_ROOT = Join-Path $previewProject 'PackageCache'
$env:UPM_NPM_CACHE_PATH = Join-Path $previewProject 'PackageCache\npm'
$env:UPM_GIT_CACHE_PATH = Join-Path $previewProject 'PackageCache\git'
New-Item -ItemType Directory -Force -Path $env:TEMP,$env:ANDROID_USER_HOME | Out-Null
$arguments = @('-batchmode','-nographics','-quit','-noUpm','-buildTarget','Android','-projectPath',('"{0}"' -f $resolved),'-executeMethod','AndroidOriginalBuild.Build','-logFile',('"{0}"' -f (Join-Path $previewOut 'android-original-build.log')))
$guard.launched=$true
$guard | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $previewOut 'android-launch-guard.json') -Encoding utf8
function Read-NdkPreferences {
    $key=[Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Software\Unity Technologies\Unity Editor 5.x')
    $entries=@(foreach($name in $key.GetValueNames()){if($name -match '^(AndroidNdkRootR23B|NdkUseEmbedded)_h'){
        [pscustomobject]@{Name=$name;Value=$key.GetValue($name);Kind=$key.GetValueKind($name).ToString()}
    }})
    $key.Close()
    return $entries
}
$ndkBefore=@(Read-NdkPreferences)
$ndkBefore | ConvertTo-Json -AsArray | Set-Content -LiteralPath (Join-Path $previewOut 'ndk-preferences-before.json') -Encoding utf8
try {
    $process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait
} finally {
    $key=[Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Software\Unity Technologies\Unity Editor 5.x',$true)
    $oldNames=@($ndkBefore | ForEach-Object { $_.Name })
    $newNames=@($key.GetValueNames())
    foreach($name in $newNames){
        if($name -match '^AndroidNdkRootR23B_h' -and $name -notin $oldNames -and $key.GetValue($name) -eq $env:ORIGINAL_PREVIEW_NDK){$key.DeleteValue($name)}
    }
    foreach($entry in $ndkBefore){$key.SetValue($entry.Name,$entry.Value,[Microsoft.Win32.RegistryValueKind]::$($entry.Kind))}
    $key.Close()
    $ndkAfter=@(Read-NdkPreferences)
    $ndkAfter | ConvertTo-Json -AsArray | Set-Content -LiteralPath (Join-Path $previewOut 'ndk-preferences-after.json') -Encoding utf8
}
$result=[ordered]@{ at=(Get-Date -Format o); pid=$process.Id; exitCode=$process.ExitCode; project=$resolved; log=(Join-Path $previewOut 'android-original-build.log'); gui=$false }
$result | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $previewOut 'android-process-result.json') -Encoding utf8
Write-Output ($result | ConvertTo-Json -Compress)
exit $process.ExitCode
