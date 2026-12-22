$ErrorActionPreference = 'Stop'

$taskRoot = Split-Path -Parent $PSScriptRoot
$projectRoot = Split-Path -Parent $taskRoot
$attempt02 = Join-Path $projectRoot 'remake_attempt02'
$attempt04 = Join-Path $projectRoot 'remake_attempt04'
$out = Join-Path $taskRoot 'final\remake_30s_V06_detailed_evidence.mp4'

$startPain = Join-Path $taskRoot 'keyframes\BEFORE_sweaty_colortrace_start_KF06.png'
$endPain = Join-Path $taskRoot 'keyframes\BEFORE_sweaty_colortrace_end_KF06.png'
$ab = Join-Path $taskRoot 'keyframes\S02_color_AB_KF06.png'
$product = Join-Path $attempt02 'clips\front_product_insert_V02.mp4'
$clipA = Join-Path $attempt02 'clips_v02\t2v_REMAKE_V02_A.mp4'
$clipB = Join-Path $attempt02 'clips_v02\t2v_REMAKE_V02_B.mp4'
$front = Join-Path $attempt04 'clips\FRONT_KF04.mp4'
$back = Join-Path $attempt04 'clips\BACK_KF04.mp4'
$audioSource = Join-Path $attempt02 'final\remake_30s_V02.mp4'

$required = @($startPain, $endPain, $ab, $product, $clipA, $clipB, $front, $back, $audioSource)
foreach ($path in $required) {
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Missing required V06 source: $path"
    }
}

Push-Location $taskRoot
try {
    $filter = @'
[0:v]scale=720:1280,zoompan=z='min(zoom+0.0017,1.07)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=720x1280:fps=24,trim=duration=1.6,setpts=PTS-STARTPTS[v0];
[1:v]scale=720:1280,zoompan=z='min(zoom+0.0010,1.07)':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.40':d=1:s=720x1280:fps=24,trim=duration=2.9,setpts=PTS-STARTPTS[v1];
[2:v]scale=720:1280,zoompan=z='1.08':x='(iw-iw/zoom)*on/47':y='ih/2-(ih/zoom/2)':d=1:s=720x1280:fps=24,trim=duration=2.0,setpts=PTS-STARTPTS[v2];
[3:v]trim=start=0:end=2.0,setpts=PTS-STARTPTS,fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1[v3];
[4:v]trim=start=0:end=2.3,setpts=PTS-STARTPTS,fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1[v4];
[5:v]trim=start=0:end=2.4,setpts=PTS-STARTPTS,fps=24,scale=780:1387,crop=720:1280:x='30+20*sin(t*1.6)':y=54,setsar=1[v5];
[6:v]trim=start=2.0:end=4.3,setpts=PTS-STARTPTS,fps=24,scale=800:1422,crop=720:1280:x='40-18*sin(t*1.4)':y=71,setsar=1[v6];
[7:v]trim=start=0:end=3.3,setpts=PTS-STARTPTS,fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1[v7];
[8:v]trim=start=0:end=3.2,setpts=PTS-STARTPTS,fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1[v8];
[9:v]trim=start=12.0:end=15.0,setpts=PTS-STARTPTS,fps=24,crop=540:960:90:0,scale=720:1280,setsar=1[v9];
[10:v]trim=start=0.8:end=3.6,setpts=PTS-STARTPTS,fps=24,scale=860:1529,crop=720:1280:x='70+24*sin(t*1.8)':y=125,setsar=1[v10];
[11:v]trim=start=11.5:end=13.7,setpts=PTS-STARTPTS,fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1[v11];
[v0][v1][v2][v3][v4][v5][v6][v7][v8][v9][v10][v11]concat=n=12:v=1:a=0[base];
[base]subtitles='input/v06_captions.ass',scale=in_range=auto:out_range=tv,format=yuv420p[vout];
[12:a]atrim=start=0:end=30,asetpts=PTS-STARTPTS,volume=0.92[aout]
'@

    & ffmpeg -y -v warning `
        -loop 1 -framerate 24 -t 2 -i $startPain `
        -loop 1 -framerate 24 -t 3.2 -i $endPain `
        -loop 1 -framerate 24 -t 2.2 -i $ab `
        -i $product `
        -i $clipB `
        -i $product `
        -i $product `
        -i $front `
        -i $back `
        -i $clipA `
        -i $product `
        -i $clipB `
        -i $audioSource `
        -filter_complex $filter -map '[vout]' -map '[aout]' `
        -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p `
        -c:a aac -b:a 192k -movflags +faststart -t 30 $out
    if ($LASTEXITCODE -ne 0) {
        throw "ffmpeg failed with exit code $LASTEXITCODE"
    }
}
finally {
    Pop-Location
}

Write-Output $out
