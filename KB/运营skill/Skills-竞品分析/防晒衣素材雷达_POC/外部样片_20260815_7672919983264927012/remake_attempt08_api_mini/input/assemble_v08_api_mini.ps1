$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$project = Split-Path -Parent $root
$source = Join-Path $project 'source_7672919983264927012.mp4'
$revealFrame = Join-Path $root 'modules\P01B_API_selected_1.0s.png'
$painAB = Join-Path $project 'remake_attempt07\modules\M01_无痕对比_FINAL.mp4'
$structure = Join-Path $root 'generated\t2v_P03_structure.mp4'
$breathable = Join-Path $root 'generated\t2v_P04_breathable.mp4'
$front = Join-Path $project 'remake_attempt04\clips\FRONT_KF04.mp4'
$back = Join-Path $project 'remake_attempt04\clips\BACK_KF04.mp4'
$cta = Join-Path $root 'generated\t2v_CTA_product_hold.mp4'
$out = Join-Path $root 'final\remake_30s_V08_API_MINI_full_skin.mp4'

$required = @($source,$revealFrame,$painAB,$structure,$breathable,$front,$back,$cta)
foreach ($path in $required) {
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Missing input: $path"
    }
}

Push-Location $root
try {
    $filter = @'
[0:v]trim=start=0:end=4.43,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=24,format=yuv420p[v0];
[1:v]scale=650:1156,zoompan=z='min(zoom+0.0008,1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=576x1024:fps=24,trim=duration=4.40,setpts=PTS-STARTPTS,format=yuv420p[v1];
[2:v]trim=start=0:end=4.90,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=24,format=yuv420p[v2];
[3:v]trim=start=0:end=5.17,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=24,format=yuv420p[v3];
[4:v]trim=start=0.75:end=5.00,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=24,tpad=stop_mode=clone:stop_duration=0.08,format=yuv420p[v4];
[5:v]trim=start=0:end=1.85,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=24,format=yuv420p[v5];
[6:v]trim=start=0:end=1.85,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=24,format=yuv420p[v6];
[7:v]trim=start=0.90:end=4.04,setpts=PTS-STARTPTS,scale=576:1024:force_original_aspect_ratio=increase,crop=576:1024,fps=24,format=yuv420p[v7];
[v0][v1][v2][v3][v4][v5][v6][v7]concat=n=8:v=1:a=0[base];
[base]subtitles='input/v08_captions.ass',format=yuv420p[vout];
[0:a]atrim=start=0:end=30.07,asetpts=PTS-STARTPTS,volume=0.15:enable='between(t,8.83,13.73)'[aout]
'@

    & ffmpeg -y -v warning `
        -i $source `
        -loop 1 -framerate 24 -t 4.40 -i $revealFrame `
        -i $painAB `
        -i $structure `
        -i $breathable `
        -i $front `
        -i $back `
        -i $cta `
        -filter_complex $filter -map '[vout]' -map '[aout]' `
        -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p `
        -c:a aac -b:a 192k -movflags +faststart -t 30.07 $out
    if ($LASTEXITCODE -ne 0) {
        throw "ffmpeg assembly failed: $LASTEXITCODE"
    }
}
finally {
    Pop-Location
}

Write-Output "DONE=$out"
