$ErrorActionPreference='Continue'
$repo='C:\x3-project'
$wtLines=@(git -C $repo worktree list --porcelain)
$paths=@($wtLines | Where-Object {$_ -like 'worktree *'} | ForEach-Object { $_.Substring(9) })
Write-Output "===REGISTERED_COUNT=$($paths.Count)==="
foreach($path in $paths){
  Write-Output "---WT:$path---"
  if(-not (Test-Path -LiteralPath $path)){ Write-Output 'MISSING_PATH'; continue }
  $item=Get-Item -LiteralPath $path
  $branch=(& git -C $path branch --show-current 2>$null)
  $head=(& git -C $path rev-parse HEAD 2>$null)
  $status=@(& git -C $path status --porcelain=v1 -uall 2>&1)
  $statusExit=$LASTEXITCODE
  $upstream=(& git -C $path rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>$null)
  $upExit=$LASTEXITCODE
  $rebase=@('rebase-merge','rebase-apply','MERGE_HEAD','CHERRY_PICK_HEAD','REVERT_HEAD') | ForEach-Object { Test-Path -LiteralPath (Join-Path (git -C $path rev-parse --git-path '') $_) }
  $topFiles=@(Get-ChildItem -LiteralPath $path -Force -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 3 FullName,LastWriteTime,Length)
  [pscustomobject]@{Path=$path;DirLastWrite=$item.LastWriteTime;Branch=$branch;HEAD=$head;StatusExit=$statusExit;StatusCount=$status.Count;Upstream=($upstream -join '');UpstreamExit=$upExit;ConflictMarkers=(($rebase | Where-Object {$_}).Count)} | Format-List
  if($status.Count -gt 0){ Write-Output 'STATUS:'; $status | Select-Object -First 80 }
  Write-Output 'TOP_FILES:'; $topFiles | Format-Table -AutoSize
}
Write-Output '===MAIN_REPO_STATES==='; foreach($repoPath in @('C:\x3-project','C:\ADHD_agent')){ Write-Output "---$repoPath---"; git -C $repoPath branch --show-current; git -C $repoPath rev-parse HEAD; git -C $repoPath status --short --branch; git -C $repoPath worktree list --porcelain | Select-Object -First 12 }
