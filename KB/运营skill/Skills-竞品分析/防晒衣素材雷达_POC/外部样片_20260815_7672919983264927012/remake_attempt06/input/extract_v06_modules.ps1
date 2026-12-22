$ErrorActionPreference = 'Stop'

$taskRoot = Split-Path -Parent $PSScriptRoot
$source = Join-Path $taskRoot 'final\remake_30s_V06_detailed_evidence.mp4'
$moduleDir = Join-Path $taskRoot 'modules'
if (-not (Test-Path -LiteralPath $source)) {
    throw "Missing source video: $source"
}
New-Item -ItemType Directory -Path $moduleDir -Force | Out-Null

$segments = @(
    @{ Name = 'S01_痛点_汗湿透色'; Start = 0.0; Duration = 4.5 },
    @{ Name = 'S02_颜色AB'; Start = 4.5; Duration = 2.0 },
    @{ Name = 'S03_商品正面'; Start = 6.5; Duration = 2.0 },
    @{ Name = 'S04_结构细节'; Start = 8.5; Duration = 2.3 },
    @{ Name = 'S05_冰丝透气概念'; Start = 10.8; Duration = 2.4 },
    @{ Name = 'S06_不易黏身'; Start = 13.2; Duration = 2.3 },
    @{ Name = 'S07_白T正面无痕'; Start = 15.5; Duration = 3.3 },
    @{ Name = 'S08_白T背面无痕'; Start = 18.8; Duration = 3.2 },
    @{ Name = 'S09_情绪反转'; Start = 22.0; Duration = 3.0 },
    @{ Name = 'S10_卖点收束'; Start = 25.0; Duration = 2.8 },
    @{ Name = 'S11_商品CTA'; Start = 27.8; Duration = 2.2 }
)

foreach ($segment in $segments) {
    $out = Join-Path $moduleDir ($segment.Name + '.mp4')
    & ffmpeg -y -v error -ss $segment.Start -i $source -t $segment.Duration `
        -map '0:v:0' -map '0:a:0?' -c:v libx264 -preset slow -crf 18 `
        -pix_fmt yuv420p -color_range tv -c:a aac -b:a 192k -movflags +faststart $out
    if ($LASTEXITCODE -ne 0) {
        throw "Failed extracting module $($segment.Name)"
    }
}

Get-ChildItem -LiteralPath $moduleDir -Filter '*.mp4' |
    Select-Object Name, Length, LastWriteTime |
    Format-Table -AutoSize
