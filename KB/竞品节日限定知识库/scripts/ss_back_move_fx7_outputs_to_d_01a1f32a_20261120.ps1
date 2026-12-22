$ErrorActionPreference='Stop'
$sourceRoot='E:\CompetitorRender\SSBack_01a1f32a_20261120\导出作业\20261120-070643-ca8904\out'
$targetRoot='D:\gamelab_cache\SSBack_01a1f32a_outputs_20261120\导出作业\20261120-070643-ca8904\out'
$resolvedSource=[IO.Path]::GetFullPath($sourceRoot)
$resolvedTarget=[IO.Path]::GetFullPath($targetRoot)
if($resolvedSource -ne $sourceRoot -or $resolvedTarget -ne $targetRoot){throw 'Unexpected resolved paths'}
if(-not $resolvedSource.StartsWith('E:\CompetitorRender\SSBack_01a1f32a_20261120\',[StringComparison]::OrdinalIgnoreCase)){throw 'Outside own source'}
if(-not $resolvedTarget.StartsWith('D:\gamelab_cache\SSBack_01a1f32a_outputs_20261120\',[StringComparison]::OrdinalIgnoreCase)){throw 'Outside own target'}
if((Get-Item -LiteralPath $resolvedSource).LinkType){throw 'Already linked; do not replace'}
if(Test-Path -LiteralPath $resolvedTarget){throw 'Target already exists; inspect before resuming'}
$files=@(Get-ChildItem -LiteralPath $resolvedSource -File -Recurse)
$bytes=($files | Measure-Object Length -Sum).Sum
if((Get-PSDrive D).Free-$bytes -lt 5.5GB){throw 'D would fall below5.5GiB; no move started'}
$before=(Get-FileHash -LiteralPath (Join-Path $resolvedSource 'manifest.json') -Algorithm SHA256).Hash
New-Item -ItemType Directory -Path $resolvedTarget -Force | Out-Null
foreach($file in $files){
 $relative=[IO.Path]::GetRelativePath($resolvedSource,$file.FullName)
 $target=[IO.Path]::GetFullPath((Join-Path $resolvedTarget $relative))
 if(-not $target.StartsWith($resolvedTarget+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Escaping target'}
 $lengthBefore=$file.Length
 $parent=Split-Path -Parent $target
 if(-not(Test-Path -LiteralPath $parent)){New-Item -ItemType Directory -Path $parent -Force | Out-Null}
 Move-Item -LiteralPath $file.FullName -Destination $target
 if((Get-Item -LiteralPath $target).Length -ne $lengthBefore){throw 'Moved file size mismatch'}
}
if(@(Get-ChildItem -LiteralPath $resolvedSource -File -Recurse).Count -ne 0){throw 'Source files remain; no junction created'}
$oldEmpty=$resolvedSource+'_empty_before_D_move_20261120'
if(Test-Path -LiteralPath $oldEmpty){throw 'Empty-directory preservation target exists'}
Move-Item -LiteralPath $resolvedSource -Destination $oldEmpty
New-Item -ItemType Junction -Path $resolvedSource -Target $resolvedTarget | Out-Null
$after=(Get-FileHash -LiteralPath (Join-Path $resolvedSource 'manifest.json') -Algorithm SHA256).Hash
if($before -ne $after){throw 'Manifest changed'}
[ordered]@{at=(Get-Date -Format o);sourceLogical=$resolvedSource;targetPhysical=$resolvedTarget;preservedEmptyTree=$oldEmpty;fileCount=$files.Count;bytes=$bytes;manifestSHA256=$after;filesDeleted=0;otherWindowsFilesTouched=$false;mediaSHAValidation='Final freezer rechecks all four media hashes against the unchanged original encoder manifest'} | ConvertTo-Json | Set-Content -LiteralPath 'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\交付暂存\A主城_20261119\SS_后半_01a1f32a\FX7媒体迁D回执.json' -Encoding utf8
Get-PSDrive D,E | Select-Object Name,Free | ConvertTo-Json -Compress
