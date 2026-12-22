$ErrorActionPreference = 'Stop'
$taskPath = [IO.Path]::GetFullPath('C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\网页元数据分片_20261120')
$taskBackup = [IO.Path]::GetFullPath('C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\网页元数据分片_20261120_before_E_backing')
$storageRoot = [IO.Path]::GetFullPath('E:\KB_归档\竞品图库_元数据分片_20261120')
$evidencePath = Join-Path $storageRoot 'evidence'
$metadataPath = Join-Path $storageRoot 'metadata'
$metadataAlias = [IO.Path]::GetFullPath('C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\网页媒体缓存_01a1ef08\media\metadata')
$allowedKB = [IO.Path]::GetFullPath('C:\ADHD_agent\KB\竞品节日限定知识库\美术资产')
if (-not $taskPath.StartsWith($allowedKB+'\') -or -not $taskBackup.StartsWith($allowedKB+'\')) { throw 'Task paths outside intended KB.' }
if (-not $evidencePath.StartsWith($storageRoot+'\') -or -not $metadataPath.StartsWith($storageRoot+'\')) { throw 'E targets outside archive root.' }
if ((Test-Path -LiteralPath $taskBackup) -or (Test-Path -LiteralPath $metadataAlias) -or (Test-Path -LiteralPath $evidencePath)) { throw 'Storage already initialized; inspect existing layout.' }
$source = Get-Item -LiteralPath $taskPath
if ($source.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Task is already a reparse point.' }
$freeBefore = [ordered]@{C=(Get-PSDrive C).Free;D=(Get-PSDrive D).Free;E=(Get-PSDrive E).Free}
New-Item -ItemType Directory -Path $evidencePath,$metadataPath -Force | Out-Null
$rows = @()
foreach ($item in Get-ChildItem -LiteralPath $taskPath -File -Recurse) {
    $relative = [IO.Path]::GetRelativePath($taskPath,$item.FullName)
    $destination = Join-Path $evidencePath $relative
    New-Item -ItemType Directory -Path ([IO.Path]::GetDirectoryName($destination)) -Force | Out-Null
    Copy-Item -LiteralPath $item.FullName -Destination $destination
    $hash = (Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash
    if ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash -ne $hash) { throw 'Evidence copy SHA mismatch.' }
    $rows += [ordered]@{source=$item.FullName;destination=$destination;sha256=$hash}
}
Rename-Item -LiteralPath $taskPath -NewName ([IO.Path]::GetFileName($taskBackup))
New-Item -ItemType Junction -Path $taskPath -Target $evidencePath | Out-Null
New-Item -ItemType Junction -Path $metadataAlias -Target $metadataPath | Out-Null
$receipt = [ordered]@{result='PASS';at=(Get-Date -Format o);task_alias=$taskPath;task_original_retained=$taskBackup;evidence_backing=$evidencePath;metadata_alias=$metadataAlias;metadata_backing=$metadataPath;copied_files=$rows;deleted_files=0;free_before=$freeBefore;free_after=[ordered]@{C=(Get-PSDrive C).Free;D=(Get-PSDrive D).Free;E=(Get-PSDrive E).Free}}
$receipt | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $taskPath 'storage-layout.json') -Encoding utf8
[pscustomobject]@{result='PASS';evidence=$evidencePath;metadata=$metadataPath;retained_backup=$taskBackup;deleted=0} | ConvertTo-Json -Compress
