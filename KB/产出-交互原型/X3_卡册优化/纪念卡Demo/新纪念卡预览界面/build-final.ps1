$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$html = [IO.File]::ReadAllText((Join-Path $root 'index.html'))

function DataUri([string]$relativePath, [string]$mime) {
    $path = Join-Path $root ($relativePath -replace '/', '\')
    if (-not (Test-Path -LiteralPath $path)) { throw "Missing asset: $relativePath" }
    return "data:$mime;base64,$([Convert]::ToBase64String([IO.File]::ReadAllBytes($path)))"
}

$video = DataUri 'assets/card_lv6_dynamic.mp4' 'video/mp4'
$poster = DataUri 'assets/card_lv6_poster.png' 'image/png'
$html = $html.Replace('assets/card_lv6_dynamic.mp4', $video)
$html = $html.Replace('assets/card_lv6_poster.png', $poster)
$output = Join-Path $root 'memorial-card-preview-final.html'
[IO.File]::WriteAllText($output, $html, [Text.UTF8Encoding]::new($false))

$checks = [ordered]@{
    output_bytes = (Get-Item -LiteralPath $output).Length
    local_video = [regex]::Matches($html, 'src="(?!data:video/)').Count
    local_poster = [regex]::Matches($html, 'poster="(?!data:image/)').Count
    benefit_items = [regex]::Matches($html, 'class="benefit-item"').Count
    unity_nodes = [regex]::Matches($html, 'data-unity-name=').Count
    x3_canvas = [regex]::Matches($html, 'width:1080px;height:1920px').Count
    redundant_badges = [regex]::Matches($html, 'MAX LEVEL PREVIEW|class="ico"|>MOV<|>FACE<|T2 · 高级金卡').Count
    face_switches = [regex]::Matches($html, 'data-face=|BtnDynamicFace|BtnStaticFace|CardFaceSwitch').Count
    redundant_descriptions = [regex]::Matches($html, 'TxtDynamicDesc|TxtSecondFaceDesc|解锁高规格动态终态|解锁第二卡面，以及').Count
}
$checks | ConvertTo-Json
if ($checks.local_video -ne 0 -or $checks.local_poster -ne 0 -or $checks.benefit_items -ne 4 -or $checks.unity_nodes -lt 5 -or $checks.x3_canvas -lt 1 -or $checks.redundant_badges -ne 0 -or $checks.face_switches -ne 0 -or $checks.redundant_descriptions -ne 0) {
    throw 'Final preview validation failed.'
}
