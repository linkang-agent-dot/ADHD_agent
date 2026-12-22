$ErrorActionPreference = 'Stop'

$taskRoot = Split-Path -Parent $PSScriptRoot
$moduleDir = Join-Path $taskRoot 'modules'
$startFrame = Join-Path $taskRoot 'keyframes\S01_start_hidden_under_whiteT_KF06_v2.png'
$endFrame = Join-Path $taskRoot 'keyframes\S01_end_hidden_under_whiteT_KF06_v2.png'
$oldS01 = Join-Path $moduleDir 'S01_痛点_汗湿透色.mp4'
$newS01 = Join-Path $moduleDir 'S01_痛点_汗湿透色_v2_hidden.mp4'
$final = Join-Path $taskRoot 'final\remake_30s_V06_1_modular_S01_fix.mp4'
$frozenModules = @(
    (Join-Path $moduleDir 'S02_颜色AB.mp4'),
    (Join-Path $moduleDir 'S03_商品正面.mp4'),
    (Join-Path $moduleDir 'S04_结构细节.mp4'),
    (Join-Path $moduleDir 'S05_冰丝透气概念.mp4'),
    (Join-Path $moduleDir 'S06_不易黏身.mp4'),
    (Join-Path $moduleDir 'S07_白T正面无痕.mp4'),
    (Join-Path $moduleDir 'S08_白T背面无痕.mp4'),
    (Join-Path $moduleDir 'S09_情绪反转.mp4'),
    (Join-Path $moduleDir 'S10_卖点收束.mp4'),
    (Join-Path $moduleDir 'S11_商品CTA.mp4')
)

$required = @($startFrame, $endFrame, $oldS01) + $frozenModules
foreach ($path in $required) {
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Missing S01 source: $path"
    }
}

Push-Location $taskRoot
try {
    $filter = @'
[0:v]scale=720:1280,zoompan=z='min(zoom+0.0030,1.115)':x='iw/2-(iw/zoom/2)+3*sin(on/4)':y='ih/2-(ih/zoom/2)+2*cos(on/5)':d=1:s=720x1280:fps=24,trim=duration=1.6,setpts=PTS-STARTPTS[v0];
[1:v]scale=720:1280,zoompan=z='min(zoom+0.0018,1.125)':x='iw/2-(iw/zoom/2)-4*sin(on/6)':y='(ih-ih/zoom)*0.40+2*cos(on/7)':d=1:s=720x1280:fps=24,trim=duration=2.9,setpts=PTS-STARTPTS[v1];
[v0][v1]concat=n=2:v=1:a=0,subtitles='input/v06_captions.ass',scale=in_range=auto:out_range=tv,format=yuv420p[vout];
[2:a]atrim=start=0:end=4.5,asetpts=PTS-STARTPTS[aout]
'@
    & ffmpeg -y -v warning `
        -loop 1 -framerate 24 -t 2 -i $startFrame `
        -loop 1 -framerate 24 -t 3.2 -i $endFrame `
        -i $oldS01 `
        -filter_complex $filter -map '[vout]' -map '[aout]' `
        -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -color_range tv `
        -c:a aac -b:a 192k -movflags +faststart -t 4.5 $newS01
    if ($LASTEXITCODE -ne 0) {
        throw "S01 v2 build failed with exit code $LASTEXITCODE"
    }

    $recomposeFilter = @'
[0:v]setpts=PTS-STARTPTS[v0];[0:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a0];
[1:v]setpts=PTS-STARTPTS[v1];[1:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a1];
[2:v]setpts=PTS-STARTPTS[v2];[2:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a2];
[3:v]setpts=PTS-STARTPTS[v3];[3:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a3];
[4:v]setpts=PTS-STARTPTS[v4];[4:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a4];
[5:v]setpts=PTS-STARTPTS[v5];[5:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a5];
[6:v]setpts=PTS-STARTPTS[v6];[6:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a6];
[7:v]setpts=PTS-STARTPTS[v7];[7:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a7];
[8:v]setpts=PTS-STARTPTS[v8];[8:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a8];
[9:v]setpts=PTS-STARTPTS[v9];[9:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a9];
[10:v]setpts=PTS-STARTPTS[v10];[10:a]aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS[a10];
[v0][a0][v1][a1][v2][a2][v3][a3][v4][a4][v5][a5][v6][a6][v7][a7][v8][a8][v9][a9][v10][a10]concat=n=11:v=1:a=1[vc][ac];
[vc]scale=in_range=auto:out_range=tv,format=yuv420p[vout];
[ac]atrim=start=0:end=30,asetpts=PTS-STARTPTS[aout]
'@
    & ffmpeg -y -v error `
        -i $newS01 `
        -i $frozenModules[0] -i $frozenModules[1] -i $frozenModules[2] `
        -i $frozenModules[3] -i $frozenModules[4] -i $frozenModules[5] `
        -i $frozenModules[6] -i $frozenModules[7] -i $frozenModules[8] `
        -i $frozenModules[9] `
        -filter_complex $recomposeFilter -map '[vout]' -map '[aout]' `
        -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -color_range tv `
        -c:a aac -b:a 192k -movflags +faststart -t 30 $final
    if ($LASTEXITCODE -ne 0) {
        throw "V06.1 recomposition failed with exit code $LASTEXITCODE"
    }
}
finally {
    Pop-Location
}

Write-Output $newS01
Write-Output $final
