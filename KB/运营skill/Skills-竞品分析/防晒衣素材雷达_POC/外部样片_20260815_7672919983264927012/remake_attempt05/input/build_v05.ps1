$ErrorActionPreference = 'Stop'

$taskRoot = Split-Path -Parent $PSScriptRoot
$source = Join-Path (Split-Path -Parent $taskRoot) 'remake_attempt04\final\remake_30s_V04_keyframe_flat.mp4'
$output = Join-Path $taskRoot 'final\remake_30s_V05_pain_camera.mp4'

if (-not (Test-Path -LiteralPath $source)) {
    throw "Missing source video: $source"
}

Push-Location $taskRoot
try {
    $filter = @'
[0:v]split=6[v0][v1][v2][v3][v4][v5];
[v0]trim=start=0:end=4.000,setpts=PTS-STARTPTS,zoompan=z='min(zoom+0.00125,1.12)':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.38':d=1:s=720x1280:fps=24[z0];
[v1]trim=start=4.000:end=8.083333,setpts=PTS-STARTPTS,zoompan=z='1.10':x='(iw-iw/zoom)*on/97':y='ih/2-(ih/zoom/2)':d=1:s=720x1280:fps=24[z1];
[v2]trim=start=8.083333:end=15.083333,setpts=PTS-STARTPTS,zoompan=z='min(zoom+0.00045,1.08)':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.43':d=1:s=720x1280:fps=24[z2];
[v3]trim=start=15.083333:end=19.125,setpts=PTS-STARTPTS,zoompan=z='1.12':x='(iw-iw/zoom)*(1-on/97)':y='ih/2-(ih/zoom/2)':d=1:s=720x1280:fps=24[z3];
[v4]trim=start=19.125:end=25.791667,setpts=PTS-STARTPTS,zoompan=z='min(zoom+0.00048,1.08)':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.40':d=1:s=720x1280:fps=24[z4];
[v5]trim=start=25.791667:end=30.208333,setpts=PTS-STARTPTS,zoompan=z='min(zoom+0.00100,1.11)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=720x1280:fps=24[z5];
[z0][z1][z2][z3][z4][z5]concat=n=6:v=1:a=0[vmove];
[vmove]subtitles='input/pain_captions_v05.ass'[vout]
'@

    & ffmpeg -y -v warning -i $source -filter_complex $filter -map '[vout]' -map '0:a?' -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $output
    if ($LASTEXITCODE -ne 0) {
        throw "ffmpeg failed with exit code $LASTEXITCODE"
    }
}
finally {
    Pop-Location
}

Write-Output $output
