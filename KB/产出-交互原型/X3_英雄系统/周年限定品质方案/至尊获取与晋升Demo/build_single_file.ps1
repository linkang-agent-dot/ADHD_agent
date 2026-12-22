param(
    [string]$Source = (Join-Path $PSScriptRoot 'X3_至尊皮肤_抽奖与晋升_交互Demo.html'),
    [string]$Output = (Join-Path $PSScriptRoot 'X3_至尊皮肤_抽奖与晋升_交互Demo_单文件.html')
)

$html = Get-Content -Raw -LiteralPath $Source -Encoding UTF8 -ErrorAction Stop
$nativeDir = Join-Path $PSScriptRoot '_assets\native'
$nativeCssPath = Join-Path $nativeDir 'native-ui.css'
$nativeCss = Get-Content -Raw -LiteralPath $nativeCssPath -Encoding UTF8

function Get-Mime([string]$path) {
    switch ([IO.Path]::GetExtension($path).ToLowerInvariant()) {
        '.png'  { 'image/png' }
        '.jpg'  { 'image/jpeg' }
        '.jpeg' { 'image/jpeg' }
        '.webp' { 'image/webp' }
        '.mp4'  { 'video/mp4' }
        default { 'application/octet-stream' }
    }
}

foreach ($file in Get-ChildItem -LiteralPath $nativeDir -File | Where-Object Extension -ne '.css') {
    $uri = 'data:' + (Get-Mime $file.FullName) + ';base64,' + [Convert]::ToBase64String([IO.File]::ReadAllBytes($file.FullName))
    $nativeCss = $nativeCss.Replace($file.Name, $uri)
}

$link = '<link rel="stylesheet" href="_assets/native/native-ui.css">'
$html = $html.Replace($link, "<style>`r`n$nativeCss`r`n</style>")

$assetDir = Join-Path $PSScriptRoot '_assets'
foreach ($file in Get-ChildItem -LiteralPath $assetDir -File) {
    $relative = '_assets/' + $file.Name
    if ($html.Contains($relative)) {
        $uri = 'data:' + (Get-Mime $file.FullName) + ';base64,' + [Convert]::ToBase64String([IO.File]::ReadAllBytes($file.FullName))
        $html = $html.Replace($relative, $uri)
    }
}

[IO.File]::WriteAllText($Output, $html, [Text.UTF8Encoding]::new($false))

$leftovers = [regex]::Matches($html, '(?:src|href)=["''][^"'']*(?:_assets/|[A-Za-z]:\\)|url\(["'']?(?:_assets/|[A-Za-z]:\\)')
if ($leftovers.Count -gt 0) {
    throw "Self-contained validation failed: $($leftovers.Count) local references remain."
}

Get-Item -LiteralPath $Output | Select-Object FullName, Length, LastWriteTime
