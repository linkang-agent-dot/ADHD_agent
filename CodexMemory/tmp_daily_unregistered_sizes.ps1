$paths=@(
 'C:\x3p-wt-regatta-title',
 'C:\x3-wt',
 'C:\x3-wt-paysignfix',
 'C:\x3-wt-push2',
 'C:\x3wt',
 'C:\x3-frost-crafting-main-test-backup-20260814-1135',
 'C:\x3-frost-crafting-test-backup-20260813',
 'C:\x3-local-build',
 'C:\x3memclient',
 'C:\ADHD_agent\worktrees\FishingDecoMiniProject',
 'C:\ADHD_agent\worktrees\.empty-cleanup-20260828'
)
$rows=@(foreach($path in $paths){
  if(Test-Path -LiteralPath $path){
    $item=Get-Item -LiteralPath $path
    $sum=Get-ChildItem -LiteralPath $path -File -Recurse -Force -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum
    $gitTop=[string](& git -C $path rev-parse --show-toplevel 2>$null)
    [pscustomobject]@{Path=$path;Exists=$true;LastWrite=$item.LastWriteTime;Bytes=[int64]($sum.Sum);Files=[int64]$sum.Count;GitTop=$gitTop}
  } else {[pscustomobject]@{Path=$path;Exists=$false}}
})
$rows | ConvertTo-Json -Depth 3
