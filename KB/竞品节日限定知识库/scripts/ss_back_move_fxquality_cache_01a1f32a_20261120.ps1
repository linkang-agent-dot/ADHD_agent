$ErrorActionPreference='Stop'
$sourceCache='E:\CompetitorRender\SSBack_01a1f32a_20261120\FXQuality7\logical'
$targetCache='D:\gamelab_cache\SSBack_01a1f32a_FXQuality7_20261120\logical'
$resolvedSource=[IO.Path]::GetFullPath($sourceCache)
$resolvedTarget=[IO.Path]::GetFullPath($targetCache)
if($resolvedSource -ne 'E:\CompetitorRender\SSBack_01a1f32a_20261120\FXQuality7\logical'){throw 'Unexpected source'}
if($resolvedTarget -ne 'D:\gamelab_cache\SSBack_01a1f32a_FXQuality7_20261120\logical'){throw 'Unexpected target'}
if(Test-Path -LiteralPath $resolvedTarget){throw 'Target already exists; inspect before resuming'}
$files=@(Get-ChildItem -LiteralPath $resolvedSource -File -Recurse)
$total=($files | Measure-Object -Property Length -Sum).Sum
$free=(Get-PSDrive D).Free
if($free-$total -lt 5GB){throw 'D would fall below5GiB; do not move'}
New-Item -ItemType Directory -Path $resolvedTarget | Out-Null
foreach($file in $files){
 $relative=[IO.Path]::GetRelativePath($resolvedSource,$file.FullName)
 $target=[IO.Path]::GetFullPath((Join-Path $resolvedTarget $relative))
 if(-not $target.StartsWith($resolvedTarget+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Escaping target'}
 $parent=Split-Path -Parent $target
 if(-not(Test-Path -LiteralPath $parent)){New-Item -ItemType Directory -Path $parent | Out-Null}
 Move-Item -LiteralPath $file.FullName -Destination $target
 if((Get-Item -LiteralPath $target).Length -ne $file.Length){throw 'Moved file size mismatch'}
}
[ordered]@{at=(Get-Date -Format o);source=$resolvedSource;target=$resolvedTarget;files=$files.Count;bytes=$total;sourceRemainingFiles=@(Get-ChildItem -LiteralPath $resolvedSource -File -Recurse).Count;noOtherFilesTouched=$true} | ConvertTo-Json | Set-Content -LiteralPath 'E:\CompetitorRender\SSBack_01a1f32a_20261120\FXQuality7\逻辑缓存迁移回执.json' -Encoding utf8
Get-PSDrive D,E | Select-Object Name,Free
