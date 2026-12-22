param(
    [string]$Source = (Join-Path $PSScriptRoot 'X3_9月英雄品质三功能_真元素拼装Demo_v5.html'),
    [string]$Output = (Join-Path $PSScriptRoot 'X3_9月英雄品质三功能_真元素拼装Demo_v5_单文件.html')
)

$html = Get-Content -Raw -LiteralPath $Source -Encoding UTF8 -ErrorAction Stop
$sourceDir = Split-Path -Parent (Resolve-Path -LiteralPath $Source)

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

# 同时覆盖 DOM src、CSS url 和 JS 运行时资源常量；按字符串字面量整体替换。
$pattern = '(?<!data:)(?:\.\./|_assets/)[^"''`\s)]+?\.(?:png|jpg|jpeg|webp|mp4)'
$refs = [regex]::Matches($html, $pattern, 'IgnoreCase') | ForEach-Object Value | Sort-Object -Unique
foreach ($ref in $refs) {
    $normalized = $ref.Replace('/', [IO.Path]::DirectorySeparatorChar)
    $resolved = [IO.Path]::GetFullPath((Join-Path $sourceDir $normalized))
    if (-not (Test-Path -LiteralPath $resolved -PathType Leaf)) {
        throw "Missing local asset: $ref -> $resolved"
    }
    $uri = 'data:' + (Get-Mime $resolved) + ';base64,' + [Convert]::ToBase64String([IO.File]::ReadAllBytes($resolved))
    $html = $html.Replace($ref, $uri)
}

[IO.File]::WriteAllText($Output, $html, [Text.UTF8Encoding]::new($false))

$leftovers = [regex]::Matches($html, '(?:\.\./|_assets/)[^"''`\s)]+?\.(?:png|jpg|jpeg|webp|mp4)', 'IgnoreCase')
if ($leftovers.Count -gt 0) { throw "Self-contained validation failed: $($leftovers.Count) local runtime references remain." }

[pscustomobject]@{
    Output = (Resolve-Path -LiteralPath $Output).Path
    Bytes = (Get-Item -LiteralPath $Output).Length
    EmbeddedAssets = ([regex]::Matches($html, 'data:(?:image|video)/')).Count
    RemainingLocalRefs = $leftovers.Count
} | Format-List
