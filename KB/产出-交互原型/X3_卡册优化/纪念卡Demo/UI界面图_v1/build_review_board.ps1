$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$assetRoot = Join-Path $projectRoot '_assets'
$referenceRoot = Join-Path $projectRoot '_references'
$templatePath = Join-Path $PSScriptRoot 'review_board.template.html'
$outputPath = Join-Path $PSScriptRoot 'X3_纪念卡升级_UI与美术出图验收看板.html'

function Convert-ToDataUri([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "Missing asset: $Path"
    }
    $ext = [IO.Path]::GetExtension($Path).ToLowerInvariant()
    $mime = switch ($ext) {
        '.png'  { 'image/png' }
        '.jpg'  { 'image/jpeg' }
        '.jpeg' { 'image/jpeg' }
        '.webp' { 'image/webp' }
        '.mp4'  { 'video/mp4' }
        default { throw "Unsupported media type: $Path" }
    }
    $bytes = [IO.File]::ReadAllBytes($Path)
    return "data:$mime;base64,$([Convert]::ToBase64String($bytes))"
}

$sources = [ordered]@{
    albumRef  = Join-Path $referenceRoot '现网纪念卡册列表页_参考.png'
    detailRef = Join-Path $referenceRoot '现网纪念卡详情升级页_参考.png'
    ui01      = Join-Path $PSScriptRoot 'UI-01_纪念卡详情升级页_双状态简化版_正式稿_v4.png'
    ui02      = Join-Path $PSScriptRoot 'UI-02_升级成功_专属回忆解锁反馈_正式稿_v1.png'
    ui03      = Join-Path $PSScriptRoot 'UI-03_专属回忆播放页_正式稿_v1.png'
    t1Card    = Join-Path $assetRoot 'samira_t1.png'
    t1Memory1 = Join-Path $assetRoot 'memory_scenes\samira_t1_memory_1.png'
    t1Memory2 = Join-Path $assetRoot 'memory_scenes\samira_t1_memory_2.png'
    t1Video   = Join-Path $assetRoot 'dynamic_cards\samira_t1_character_idle_loop_3s_v2.mp4'
    t2Face1   = Join-Path $assetRoot 'samira_t2_face1.png'
    t2Face2   = Join-Path $assetRoot 'samira_t2.png'
    t2Memory1 = Join-Path $assetRoot 'memory_scenes\samira_t2_memory_1.png'
    t2Memory2 = Join-Path $assetRoot 'memory_scenes\samira_t2_memory_2.png'
    t2Video1  = Join-Path $assetRoot 'dynamic_cards\samira_t2_face1_character_idle_loop_3s_v2.mp4'
    t2Video2  = Join-Path $assetRoot 'dynamic_cards\samira_t2_face2_character_idle_loop_3s_v2.mp4'
}

$assets = [ordered]@{}
foreach ($entry in $sources.GetEnumerator()) {
    $assets[$entry.Key] = Convert-ToDataUri $entry.Value
}

$template = Get-Content -Raw -LiteralPath $templatePath
$json = $assets | ConvertTo-Json -Compress
if (-not $template.Contains('/*__ASSETS__*/')) {
    throw 'Template asset marker is missing.'
}
$html = $template.Replace('/*__ASSETS__*/', $json)
[IO.File]::WriteAllText($outputPath, $html, [Text.UTF8Encoding]::new($false))

Write-Output $outputPath
