$repo='C:\x3-project'
$wtLines=@(git -C $repo worktree list --porcelain)
$paths=@($wtLines | Where-Object {$_ -like 'worktree *'} | ForEach-Object { $_.Substring(9) })
foreach($path in $paths){
  $branch=[string](& git -C $path branch --show-current 2>$null)
  $head=[string](& git -C $path rev-parse HEAD 2>$null)
  $status=@(& git -C $path status --porcelain=v1 -uall 2>$null)
  $up=[string](& git -C $path rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>$null)
  $remoteRefs=@(& git -C $path for-each-ref --contains $head --format='%(refname:short)' refs/remotes/origin 2>$null)
  $aheadAny=[int](& git -C $path rev-list --count "$head" --not --remotes=origin 2>$null)
  $same=''; $track=''; $lsExit=0
  if($branch){ $sameLines=@(& git -C $path ls-remote origin ("refs/heads/"+$branch) 2>&1); $lsExit=$LASTEXITCODE; $same=($sameLines -join ' ') }
  if($up -and $up -like 'origin/*'){ $trackName=$up.Substring(7); $trackLines=@(& git -C $path ls-remote origin ("refs/heads/"+$trackName) 2>&1); $track=($trackLines -join ' ') }
  $item=Get-Item -LiteralPath $path
  [pscustomobject]@{Path=$path;DirLastWrite=$item.LastWriteTime;Branch=$branch;HEAD=$head;DirtyFiles=$status.Count;Upstream=$up;RemoteBranchesContaining=($remoteRefs -join ',');LocalOnlyCommitCount=$aheadAny;SameBranchLsRemote=$same;TrackedLsRemote=$track;LsExit=$lsExit} | ConvertTo-Json -Compress
}
