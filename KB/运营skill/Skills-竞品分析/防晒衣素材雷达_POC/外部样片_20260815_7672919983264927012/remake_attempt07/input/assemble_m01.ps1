$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$before = Join-Path $root 'keyframes\KF01_BACK_BEFORE_visible_trace_USER.png'
$after = Join-Path $root 'keyframes\KF02_BACK_AFTER_zero_trace_APPROVED.png'
$captions = Join-Path $PSScriptRoot 'm01_captions.ass'
$raw = Join-Path $root 'modules\M01_无痕对比_raw.mp4'
$final = Join-Path $root 'modules\M01_无痕对比_FINAL.mp4'

foreach ($path in @($before, $after, $captions)) {
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Missing input: $path"
    }
}

ffmpeg -y `
    -loop 1 -framerate 30 -t 2.5 -i $before `
    -loop 1 -framerate 30 -t 2.5 -i $after `
    -filter_complex "[0:v]scale=640:1042:force_original_aspect_ratio=increase,crop=640:1042,zoompan=z='min(zoom+0.00045,1.035)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=576x1024:fps=30,format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]scale=640:1138:force_original_aspect_ratio=increase,crop=640:1138,zoompan=z='min(zoom+0.00030,1.025)':x='iw/2-(iw/zoom/2)+6*sin(on/18)':y='ih/2-(ih/zoom/2)':d=1:s=576x1024:fps=30,format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[outv]" `
    -map '[outv]' -an -r 30 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart $raw
if ($LASTEXITCODE -ne 0) { throw "ffmpeg raw assembly failed: $LASTEXITCODE" }

$assArg = $captions.Replace('\', '/').Replace(':', '\:')
ffmpeg -y -i $raw -vf "ass='$assArg'" -an -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart $final
if ($LASTEXITCODE -ne 0) { throw "ffmpeg caption assembly failed: $LASTEXITCODE" }

Write-Output "DONE=$final"
