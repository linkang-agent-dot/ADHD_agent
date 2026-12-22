$ErrorActionPreference = 'Stop'
$sprintRoot = 'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\交付暂存\A主城_20261119\LW角色发黑_01a1f6a7\冲刺_1356'
$sprintPython = 'C:\Python314\pythonw.exe'
$sprintReporter = 'C:\ADHD_agent\KB\竞品节日限定知识库\scripts\competitor_sprint_hourly_01a1f6a7.py'
$sprintTaskName = 'Codex-CompetitorSprint-01a1f6a7-Hourly'
if (-not (Test-Path -LiteralPath $sprintPython) -or -not (Test-Path -LiteralPath $sprintReporter)) { throw 'Verified Python/reporter missing' }
New-Item -ItemType Directory -Path $sprintRoot -Force | Out-Null
$sprintStatePath = Join-Path $sprintRoot '状态.json'
if (-not (Test-Path -LiteralPath $sprintStatePath)) {
    $sprintState = [ordered]@{
        active = $true
        authority = 'User-forwarded leader13:56 sprint through Sunday24:00, hourly evidence report'
        deadline = '2026-11-23T00:00:00+08:00'
        checkpoint_at = [DateTimeOffset]::Now.ToString('o')
        SS_scope_total = 40
        SS_complete = 40
        LW_color_approval = [ordered]@{
            status = 'pending'
            evidence = 'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\交付暂存\A主城_20261119\LW角色发黑_01a1f6a7\报审_1127同帧.json'
            requirement = 'Earlier leader11:03/11:27 explicitly requires three color samples approved before LW bulk;13:56 did not explicitly revoke this gate'
        }
        LW_bulk_review_events = @()
        official_replacement_ids = @()
        current_phase = 'SS40 delivered; three LW native color samples submitted; prepare compatible first10 without starting unapproved bulk'
        per_asset_stall_minutes = 30
        per10_report_required = $true
        disk_policy = 'Latest13:56: D<5GiB new files go E; no old D-low rendering stop. No deletion without leader approval.'
        AWM_policy = 'Weekdays daytime max3 free devices;21-09 and Saturday/Sunday unlimited free devices; no stealing; uninstall/return.'
        ETA_basis = 'First approved LW10 measures real batch throughput; do not invent ETA from SS rate.'
    }
    [IO.File]::WriteAllText($sprintStatePath, ($sprintState | ConvertTo-Json -Depth 8), [Text.UTF8Encoding]::new($false))
}
$sprintNow = Get-Date
$sprintNextHour = $sprintNow.Date.AddHours($sprintNow.Hour + 1)
$sprintDeadline = [datetime]'2026-11-23T00:00:00'
if ($sprintNextHour -ge $sprintDeadline) { throw 'Sprint window is ending; do not install a new repeating task' }
$sprintAction = New-ScheduledTaskAction -Execute $sprintPython -Argument ('-X utf8 "{0}"' -f $sprintReporter) -WorkingDirectory $sprintRoot
$sprintTrigger = New-ScheduledTaskTrigger -Once -At $sprintNextHour -RepetitionInterval ([TimeSpan]::FromHours(1)) -RepetitionDuration ($sprintDeadline.AddMinutes(1) - $sprintNextHour)
$sprintTrigger.EndBoundary = $sprintDeadline.AddMinutes(2).ToString('s')
$sprintSettings = New-ScheduledTaskSettingsSet -Hidden -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit ([TimeSpan]::FromMinutes(3))
$sprintPrincipal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$sprintExisting = Get-ScheduledTask -TaskName $sprintTaskName -ErrorAction SilentlyContinue
if ($null -eq $sprintExisting) {
    Register-ScheduledTask -TaskName $sprintTaskName -Action $sprintAction -Trigger $sprintTrigger -Settings $sprintSettings -Principal $sprintPrincipal -Description 'User-authorized hourly competitor sprint reports through2026-11-22 24:00. Reads actual evidence only; no rendering, leases, purchases or color approval.' | Out-Null
} else {
    if ($sprintExisting.Actions.Execute -ne $sprintPython -or $sprintExisting.Actions.Arguments -notlike '*competitor_sprint_hourly_01a1f6a7.py*') { throw 'Task name belongs to another action; leave it untouched' }
}
$sprintTask = Get-ScheduledTask -TaskName $sprintTaskName
$sprintInfo = Get-ScheduledTaskInfo -TaskName $sprintTaskName
$sprintReceipt = [ordered]@{ at=[DateTimeOffset]::Now.ToString('o'); task=$sprintTaskName; state=$sprintTask.State.ToString(); execute=$sprintTask.Actions.Execute; arguments=$sprintTask.Actions.Arguments; start=$sprintTask.Triggers.StartBoundary; end=$sprintTask.Triggers.EndBoundary; interval=$sprintTask.Triggers.Repetition.Interval; hidden=$sprintTask.Settings.Hidden; nextRun=$sprintInfo.NextRunTime.ToString('o'); accountScope='Current user interactive token; runs when Windows/user session is available. StartWhenAvailable handles late execution; reporter labels actual time.'; autoRender=$false; sourceDeletion=$false }
[IO.File]::WriteAllText((Join-Path $sprintRoot '定时任务回执.json'), ($sprintReceipt | ConvertTo-Json -Depth 8), [Text.UTF8Encoding]::new($false))
$sprintReceipt | ConvertTo-Json -Depth 8 -Compress
