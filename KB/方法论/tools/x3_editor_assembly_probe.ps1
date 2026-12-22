param(
    [Parameter(Mandatory = $true)][string[]]$AssemblyPath,
    [Parameter(Mandatory = $true)][string]$OutputPath
)

# Run in a separate pwsh process. Reads DLL bytes into this process only;
# does not contact Unity, invoke game methods, or write any project files.
$ErrorActionPreference = 'Stop'
$rows = @(foreach ($candidate in $AssemblyPath) {
    $resolved = (Resolve-Path -LiteralPath $candidate).Path
    $before = Get-Item -LiteralPath $resolved
    $beforeLength = $before.Length
    $beforeTime = $before.LastWriteTimeUtc.Ticks
    $bytes = [System.IO.File]::ReadAllBytes($resolved)
    $after = Get-Item -LiteralPath $resolved
    if ($beforeLength -ne $after.Length -or $beforeTime -ne $after.LastWriteTimeUtc.Ticks) {
        throw "DLL changed during read; retry only after its writer is idle: $resolved"
    }
    $assembly = [System.Reflection.Assembly]::Load($bytes)
    $versionType = $assembly.GetType('GameCommon.VersionControl', $false)
    if ($null -eq $versionType) { throw "VersionControl missing: $resolved" }
    [pscustomobject]@{
        path = $resolved
        sha256 = [Convert]::ToHexString([System.Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
        bytes = $bytes.Length
        mvid = $assembly.ManifestModule.ModuleVersionId.ToString()
        message_version = $versionType.GetField('MESSAGE_VERSION').GetRawConstantValue()
        message_md5 = $versionType.GetField('MESSAGE_FILE_MD5').GetRawConstantValue()
        has_small_wheel_config_type = ($null -ne $assembly.GetType('GameCommon.Cfg.CActvSmallRandomWheel', $false))
    }
})
[pscustomobject]@{
    observed_at = [DateTimeOffset]::Now.ToString('o')
    mode = 'offline-only; metadata read in separate pwsh process, no Unity calls'
    assemblies = $rows
} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $OutputPath -Encoding utf8
$rows | Select-Object path,message_version,mvid,has_small_wheel_config_type | Format-Table -AutoSize
