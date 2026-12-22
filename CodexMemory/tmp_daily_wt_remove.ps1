$repo='C:\x3-project'
$targets=@('C:\x3-wt-bg17dev','C:\x3-wt-hwfix','C:\x3p-wt-regatta-title')
$before=(Get-PSDrive C).Free
$rows=@(foreach($path in $targets){
  $existsBefore=Test-Path -LiteralPath $path
  $out=@(); $exit=$null
  if($existsBefore){ $out=@(& git -C $repo worktree remove -- $path 2>&1); $exit=$LASTEXITCODE }
  [pscustomobject]@{Path=$path;ExistsBefore=$existsBefore;ExitCode=$exit;Output=($out -join ' ');ExistsAfter=(Test-Path -LiteralPath $path)}
})
$after=(Get-PSDrive C).Free
[pscustomobject]@{BeforeFree=$before;AfterFree=$after;Delta=$after-$before;Removed=$rows} | ConvertTo-Json -Depth 5
