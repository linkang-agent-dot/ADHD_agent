$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$oldRoot = Split-Path -Parent $root
$oldModules = Join-Path $oldRoot 'remake_attempt06\modules'
$m01 = Join-Path $root 'modules\M01_无痕对比_FINAL.mp4'
$s02 = Join-Path $oldModules 'S02_颜色AB.mp4'
$s03 = Join-Path $oldModules 'S03_商品正面.mp4'
$s04 = Join-Path $oldModules 'S04_结构细节.mp4'
$s05 = Join-Path $oldModules 'S05_冰丝透气概念.mp4'
$s06 = Join-Path $oldModules 'S06_不易黏身.mp4'
$s07 = Join-Path $oldModules 'S07_白T正面无痕.mp4'
$s08 = Join-Path $oldModules 'S08_白T背面无痕.mp4'
$s09 = Join-Path $oldModules 'S09_情绪反转.mp4'
$s10 = Join-Path $oldModules 'S10_卖点收束.mp4'
$s11 = Join-Path $oldModules 'S11_商品CTA.mp4'
$out = Join-Path $root 'final\remake_30s_V07_reference_script.mp4'

foreach ($path in @($m01,$s02,$s03,$s04,$s05,$s06,$s07,$s08,$s09,$s10,$s11)) {
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Missing input: $path"
    }
}

# 0-5 hook; 5-9 product reveal; 9-14.5 action; 14.5-20 structure;
# 20-23 breathability; 23-27 white-T proof; 27-30 CTA.
ffmpeg -y `
    -i $m01 `
    -i $s11 -i $s04 `
    -i $s09 -i $s06 `
    -i $s03 -i $s04 -i $s10 `
    -i $s05 -i $s02 `
    -i $s07 -i $s08 `
    -i $s11 `
    -filter_complex "[0:v]trim=duration=5.00,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v0];[1:v]trim=duration=2.21,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v1];[2:v]trim=duration=1.79,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v2];[3:v]trim=duration=3.00,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v3];[4:v]trim=duration=2.33,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,tpad=stop_mode=clone:stop_duration=0.17,format=yuv420p[v4];[5:v]trim=duration=2.00,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v5];[6:v]trim=duration=2.33,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v6];[7:v]trim=duration=1.17,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v7];[8:v]trim=duration=2.42,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v8];[9:v]trim=duration=0.58,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v9];[10:v]trim=duration=2.00,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v10];[11:v]trim=duration=2.00,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,format=yuv420p[v11];[12:v]trim=duration=2.21,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=30,tpad=stop_mode=clone:stop_duration=0.86,format=yuv420p[v12];[v0][v1][v2][v3][v4][v5][v6][v7][v8][v9][v10][v11][v12]concat=n=13:v=1:a=0[outv]" `
    -map '[outv]' -an -r 30 -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -movflags +faststart $out
if ($LASTEXITCODE -ne 0) { throw "ffmpeg full assembly failed: $LASTEXITCODE" }

Write-Output "DONE=$out"
