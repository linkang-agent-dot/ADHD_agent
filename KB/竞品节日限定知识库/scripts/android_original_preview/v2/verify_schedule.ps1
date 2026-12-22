$ErrorActionPreference = 'Stop'
$source = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'OriginalBundlePlayer.cs') -Raw
$match = [regex]::Match($source, '(?s)// BEGIN_PURE_FRAME_COUNT\s*(.*?)\s*// END_PURE_FRAME_COUNT')
if (-not $match.Success) { throw 'Actual v2 sample-count method was not found' }
Add-Type -TypeDefinition ('using System; public static class CycleScheduleV2Spec { ' + $match.Groups[1].Value + ' }')
$cases = @(
    @{ name='black_crow_native'; duration=(32.0/3.0); fps=12; expected=128 },
    @{ name='double_boundary_noise'; duration=((32.0/3.0)+1e-12); fps=12; expected=128 },
    @{ name='float_boundary_noise'; duration=([double][single](32.0/3.0)); fps=12; expected=128 },
    @{ name='exact_ten_seconds'; duration=10.0; fps=12; expected=120 },
    @{ name='real_fractional_final_hold'; duration=17.26385; fps=12; expected=208 },
    @{ name='subframe_period'; duration=0.02; fps=12; expected=1 },
    @{ name='real_time_beyond_boundary'; duration=10.66675; fps=12; expected=129 }
)
$results = @(foreach ($case in $cases) {
    $count = [CycleScheduleV2Spec]::CycleFrameCount($case.duration, $case.fps)
    if ($count -ne $case.expected) { throw ('Wrong frame count: '+$case.name) }
    $sum = 0.0
    for ($index=0; $index -lt $count; $index++) {
        $time = $index / [double]$case.fps
        $next = if ($index+1 -lt $count) { ($index+1) / [double]$case.fps } else { $case.duration }
        $hold = $next-$time
        if ($hold -le 0 -or $time -ge $case.duration) { throw ('Invalid sample/hold: '+$case.name) }
        $sum += $hold
    }
    if ([Math]::Abs($sum-$case.duration) -gt 1e-10) { throw ('Lost source duration: '+$case.name) }
    [pscustomobject]@{ name=$case.name; duration=$case.duration; fps=$case.fps; frames=$count; last_time=(($count-1)/[double]$case.fps); last_hold=($case.duration-($count-1)/[double]$case.fps); total_hold=$sum; result='PASS' }
})
$report = [ordered]@{ scope='Actual pure C# frame-count method extracted from v2; Unity runtime/build not executed'; cases=$results; result='PASS' }
$kb = 'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\Android原资源播放器\v2'
New-Item -ItemType Directory -Force -Path $kb | Out-Null
$report | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $kb '采样算术核验.json') -Encoding UTF8
$results | Format-Table name,frames,last_hold,result -AutoSize
