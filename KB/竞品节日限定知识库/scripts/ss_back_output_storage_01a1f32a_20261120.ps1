param([Parameter(Mandatory=$true)][string]$Job,[ValidateSet('原生作业','导出作业')][string]$Kind='原生作业')
$ErrorActionPreference='Stop'
if($Job -notmatch '^20261120-[0-9]{6}-[0-9a-f]{6}$'){throw 'Only explicit current-day own job IDs'}
$logicalRoot='E:\CompetitorRender\SSBack_01a1f32a_20261120'
$physicalRoot='D:\gamelab_cache\SSBack_01a1f32a_outputs_20261120'
$logical=[IO.Path]::GetFullPath((Join-Path (Join-Path $logicalRoot $Kind) $Job))
$physical=[IO.Path]::GetFullPath((Join-Path (Join-Path $physicalRoot $Kind) $Job))
if(-not $logical.StartsWith($logicalRoot+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Unexpected logical path'}
if(-not $physical.StartsWith($physicalRoot+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Unexpected physical path'}
if(Test-Path -LiteralPath $logical){throw 'Existing output path must not be replaced'}
if(Test-Path -LiteralPath $physical){throw 'Existing physical path must not be replaced'}
if((Get-PSDrive D).Free -lt 6GB){throw 'Less than6GiB on D, hold output reservation'}
New-Item -ItemType Directory -Path $physical -Force | Out-Null
New-Item -ItemType Junction -Path $logical -Target $physical | Out-Null
[ordered]@{at=(Get-Date -Format o);job=$Job;kind=$Kind;logical=$logical;physical=$physical;scope='Only new own output, original sources/frozen prior jobs untouched; directory junction keeps existing logical manifest paths'} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $physical 'storage-location.json') -Encoding utf8
Get-Item -LiteralPath $logical | Select-Object FullName,LinkType,Target
