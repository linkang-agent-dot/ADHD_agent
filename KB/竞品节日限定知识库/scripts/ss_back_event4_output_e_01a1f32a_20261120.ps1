param()
$ErrorActionPreference='Stop'
$job='20261120-084912-888537'
$root='E:\CompetitorRender\SSBack_01a1f32a_20261120\原生作业'
$logical=[IO.Path]::GetFullPath((Join-Path $root $job))
$old=Get-Item -LiteralPath $logical
if($old.LinkType -ne 'Junction' -or $old.Target -ne ('D:\gamelab_cache\SSBack_01a1f32a_outputs_20261120\原生作业\'+$job)){throw 'Only this exact own empty reservation may move'}
$files=@(Get-ChildItem -LiteralPath $logical -File -Recurse)
if($files.Count -ne 1 -or $files[0].Name -ne 'storage-location.json'){throw 'Already contains artifacts; do not change storage'}
$saved=Join-Path $root ($job+'_D_unused_reservation')
if(Test-Path -LiteralPath $saved){throw 'Already changed'}
if(-not $logical.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Outside own output root'}
if((Get-PSDrive E).Free -lt 6GB){throw 'E free below6GiB'}
Rename-Item -LiteralPath $logical -NewName ($job+'_D_unused_reservation')
New-Item -ItemType Directory -Path $logical | Out-Null
[ordered]@{at=(Get-Date -Format o);job=$job;physical=$logical;priorEmptyReservationRetained=$saved;deletedFiles=0;reason='D near5GiB; use E before original artifacts fetched. Original input and source frames unchanged.'} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $logical 'storage-location.json') -Encoding utf8
Get-Item -LiteralPath $logical | Select-Object FullName,LinkType
