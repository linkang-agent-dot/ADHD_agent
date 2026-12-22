param(
    [Parameter(Mandatory=$true)][string]$PatchBundle,
    [Parameter(Mandatory=$true)][string]$Journal,
    [Parameter(Mandatory=$true)][string]$RunId,
    [switch]$DryRun,
    [switch]$FixtureMode,
    [int]$FaultAfterFiles = 0,
    [ValidateSet('source-temp-half','index-temp-half')][string]$FaultStage
)
$ErrorActionPreference = 'Stop'
$restoreScript = Join-Path $PSScriptRoot 'x3_restore_inflight.py'
$restoreArgs = @('-X', 'utf8', $restoreScript, '--patch-bundle', $PatchBundle, '--journal', $Journal, '--run-id', $RunId)
if ($DryRun) { $restoreArgs += '--dry-run' }
if ($FixtureMode) { $restoreArgs += '--fixture-mode' }
if ($FaultAfterFiles -gt 0) { $restoreArgs += @('--fault-after-files', [string]$FaultAfterFiles) }
if ($FaultStage) { $restoreArgs += @('--fault-stage', $FaultStage) }
& python @restoreArgs
exit $LASTEXITCODE
