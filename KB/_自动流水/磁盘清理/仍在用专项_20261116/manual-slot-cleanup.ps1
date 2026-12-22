# Human-run handoff only. Do not invoke from the assistant after policy rejection.
# User approved these five completed task folders on 2026-11-16.
$ErrorActionPreference = 'Stop'
$approvedPaths = @(
    'D:\X3SlotR7c_20261110',
    'D:\X3SlotR7d_20261110',
    'D:\X3SlotR7f_20261110',
    'D:\X3SlotR7g_20261111',
    'D:\X3SlotR7i_20261111'
)
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$evidenceRoot = Join-Path $PSScriptRoot ('manual-slot-run-' + $stamp)
New-Item -ItemType Directory -Path $evidenceRoot -Force | Out-Null
$resultFile = Join-Path $evidenceRoot 'results.json'
$beforeFree = (Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='D:'").FreeSpace
$results = @()

try {
    $listing = @(git -C 'C:\x3-project' worktree list --porcelain)
    if ($LASTEXITCODE -ne 0) { throw 'Cannot verify Git worktree registrations.' }
    $registered = @($listing | Where-Object { $_ -like 'worktree *' } | ForEach-Object {
        $_.Substring(9).Replace('/', '\').TrimEnd('\')
    })

    # Check every existing source before any deletion.
    foreach ($candidate in $approvedPaths) {
        if (-not (Test-Path -LiteralPath $candidate)) { continue }
        $resolved = (Resolve-Path -LiteralPath $candidate).Path.TrimEnd('\')
        if (-not [string]::Equals($resolved, $candidate, [StringComparison]::OrdinalIgnoreCase)) {
            throw "Redirected source path: $candidate"
        }
        if ([IO.Path]::GetDirectoryName($resolved) -ne 'D:\') {
            throw "Source outside approved D-drive root: $resolved"
        }
        if ((Get-Item -LiteralPath $resolved -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Redirected source: $resolved"
        }
        foreach ($worktree in $registered) {
            if ($worktree -eq $resolved -or
                $worktree.StartsWith($resolved + '\', [StringComparison]::OrdinalIgnoreCase) -or
                $resolved.StartsWith($worktree + '\', [StringComparison]::OrdinalIgnoreCase)) {
                throw "Git worktree overlap: $resolved"
            }
        }
        $unsafe = @(Get-ChildItem -LiteralPath $resolved -Force -Recurse -ErrorAction Stop |
            Where-Object { $_.Name -eq '.git' -or ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) } |
            Select-Object -First 1)
        if ($unsafe.Count) { throw "Git metadata or linked child found: $resolved" }
    }

    foreach ($candidate in $approvedPaths) {
        $entry = [ordered]@{ Path=$candidate; Status='pending'; Error=$null }
        if (-not (Test-Path -LiteralPath $candidate)) {
            $entry.Status = 'already_absent'
        } else {
            $needle = $candidate.Replace('\', '/').ToLowerInvariant()
            $busy = @(Get-CimInstance Win32_Process | Where-Object {
                (($_.CommandLine + ' ' + $_.ExecutablePath).Replace('\', '/').ToLowerInvariant()).Contains($needle)
            } | Select-Object ProcessId,Name)
            if ($busy.Count) {
                $entry.Status = 'kept_in_use'
                $entry.Error = $busy | ConvertTo-Json -Compress
            } else {
                # Preserve small decision/restore receipts, not duplicate binary backups.
                $receiptRoot = Join-Path $evidenceRoot ([IO.Path]::GetFileName($candidate))
                New-Item -ItemType Directory -Path $receiptRoot -Force | Out-Null
                foreach ($name in @('baseline.json','plan.json','restored.json','restore_run.log','protocol_gate.json','protocol_staged_gate.json')) {
                    $source = Join-Path $candidate $name
                    if (Test-Path -LiteralPath $source -PathType Leaf) {
                        Copy-Item -LiteralPath $source -Destination (Join-Path $receiptRoot $name)
                    }
                }
                try {
                    Remove-Item -LiteralPath $candidate -Recurse -Force -ErrorAction Stop
                    $entry.Status = if (Test-Path -LiteralPath $candidate) { 'partial' } else { 'deleted' }
                } catch {
                    $entry.Status = 'partial_or_failed'
                    $entry.Error = $_.Exception.Message
                }
            }
        }
        $results += [pscustomobject]$entry
        $results | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $resultFile -Encoding utf8
        Write-Host ($entry.Status + '  ' + $candidate)
    }
} catch {
    $_.Exception.Message | Set-Content -LiteralPath (Join-Path $evidenceRoot 'preflight-error.txt') -Encoding utf8
    Write-Error $_
    exit 1
}

$afterFree = (Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='D:'").FreeSpace
$summary = [pscustomobject]@{
    FinishedAt=(Get-Date -Format o)
    Deleted=@($results | Where-Object {$_.Status -eq 'deleted'}).Count
    AlreadyAbsent=@($results | Where-Object {$_.Status -eq 'already_absent'}).Count
    RetainedOrFailed=@($results | Where-Object {$_.Status -notin @('deleted','already_absent')}).Count
    DFreeGiB=[math]::Round($afterFree/1GB,3)
    DNetChangeGiB=[math]::Round(($afterFree-$beforeFree)/1GB,3)
}
$summary | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $evidenceRoot 'summary.json') -Encoding utf8
$summary | Format-List
Write-Host ('Evidence: ' + $evidenceRoot)
if ($summary.RetainedOrFailed -gt 0) { exit 1 }
exit 0
