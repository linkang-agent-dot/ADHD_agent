$ErrorActionPreference = 'Stop'
$cacheRoot = [IO.Path]::GetFullPath('D:\gamelab_cache\skin_catalog_8games_20261117')
$archiveRoot = [IO.Path]::GetFullPath('E:\KB_归档\竞品图库_已上传tar_20261120')
$receiptPath = 'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\已上传tar迁移E_20261120.json'
$names = @('external-media-20261119.tar.gz','lw-lz-media-delta-20261119.tar.gz','lw-city-batch2-20261119.tar.gz')
if (Test-Path -LiteralPath $receiptPath) { throw 'Receipt exists; inspect it before resuming instead of repeating a move.' }
$beforeD = (Get-PSDrive D).Free
$beforeE = (Get-PSDrive E).Free
$rows = @()
foreach ($name in $names) {
    $source = [IO.Path]::GetFullPath((Join-Path $cacheRoot $name))
    $target = [IO.Path]::GetFullPath((Join-Path $archiveRoot $name))
    if (-not $source.StartsWith($cacheRoot + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Source outside approved cache.' }
    if (-not $target.StartsWith($archiveRoot + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Target outside approved archive.' }
    $item = Get-Item -LiteralPath $source
    if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Expected an ordinary archive file.' }
    if (Test-Path -LiteralPath $target) { throw "Archive destination already exists: $target" }
    $rows += [pscustomobject]@{ source=$source; target=$target; bytes=$item.Length; sha256=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant(); state='preflight_verified' }
}
$total = ($rows | Measure-Object bytes -Sum).Sum
if ($beforeE -lt ($total + 1GB)) { throw 'Insufficient E capacity with 1GiB reserve.' }
$receipt = [ordered]@{ result='MOVING'; authority='LEADER_DISPATCH 2026-11-20 01:03: move only the three uploaded tar files to E; do not delete'; started_at=(Get-Date -Format o); D_free_before_bytes=$beforeD; E_free_before_bytes=$beforeE; archive_root=$archiveRoot; total_bytes=$total; files=$rows }
$receipt | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $receiptPath -Encoding utf8
New-Item -ItemType Directory -Path $archiveRoot -Force | Out-Null
foreach ($row in $rows) {
    if ((Get-FileHash -LiteralPath $row.source -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256) { throw 'Source changed after preflight.' }
    Move-Item -LiteralPath $row.source -Destination $row.target
    $after = Get-Item -LiteralPath $row.target
    $afterSHA = (Get-FileHash -LiteralPath $row.target -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($after.Length -ne $row.bytes -or $afterSHA -ne $row.sha256 -or (Test-Path -LiteralPath $row.source)) { throw 'Post-move verification failed; inspect both paths.' }
    $row.state = 'moved_sha256_verified'
    $receipt | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $receiptPath -Encoding utf8
}
$receipt.result = 'PASS'
$receipt['completed_at'] = Get-Date -Format o
$receipt['moved_count'] = $rows.Count
$receipt['D_free_after_bytes'] = (Get-PSDrive D).Free
$receipt['E_free_after_bytes'] = (Get-PSDrive E).Free
$receipt['D_observed_free_gain_bytes'] = $receipt.D_free_after_bytes - $beforeD
$receipt | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $receiptPath -Encoding utf8
[pscustomobject]@{ result='PASS'; moved=$rows.Count; retained_bytes=$total; D_free_GiB=[math]::Round($receipt.D_free_after_bytes/1GB,3); receipt=$receiptPath } | ConvertTo-Json -Compress
