$ErrorActionPreference = 'Stop'

$taskRoot = 'C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827'
$previewPath = Join-Path $taskRoot 'data\free_removal_preview.json'
$screenshotRoot = [System.IO.Path]::GetFullPath((Join-Path $taskRoot 'screenshots')) + [System.IO.Path]::DirectorySeparatorChar
$preview = Get-Content -Raw -LiteralPath $previewPath | ConvertFrom-Json
$targets = @(
    $preview.remove_cards | ForEach-Object {
        [System.IO.Path]::GetFullPath([string]$_.image)
    }
)
$invalidTargets = @(
    $targets | Where-Object {
        -not $_.StartsWith($screenshotRoot, [System.StringComparison]::OrdinalIgnoreCase)
    }
)
if ($invalidTargets.Count -gt 0) {
    throw "Refusing delete: $($invalidTargets.Count) target(s) outside screenshot root $screenshotRoot"
}

$existingTargets = @($targets | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf })
foreach ($targetPath in $existingTargets) {
    Remove-Item -LiteralPath $targetPath -Force
}

$remainingTargets = @($targets | Where-Object { Test-Path -LiteralPath $_ })
$remainingWebP = @(Get-ChildItem -LiteralPath $screenshotRoot -Filter '*.webp' -File)
[pscustomobject]@{
    Deleted = $existingTargets.Count
    RemainingTargets = $remainingTargets.Count
    RemainingWebP = $remainingWebP.Count
    ScreenshotRoot = $screenshotRoot
} | ConvertTo-Json -Compress
