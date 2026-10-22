param(
    [Parameter(Mandatory = $true)][string]$Repo,
    [Parameter(Mandatory = $true)][string]$BaseRef,
    [Parameter(Mandatory = $true)][string]$TargetPath,
    [Parameter(Mandatory = $true)][string]$Branch,
    [Parameter(Mandatory = $true)][string]$Message
)

$ErrorActionPreference = 'Stop'

function Invoke-Git {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Args)
    $output = & git -C $Repo @Args
    if ($LASTEXITCODE -ne 0) {
        throw "git $($Args -join ' ') failed with exit $LASTEXITCODE"
    }
    return $output
}

$repoRoot = (Resolve-Path -LiteralPath $Repo).Path
$targetAbsolute = (Resolve-Path -LiteralPath (Join-Path $repoRoot $TargetPath)).Path
if (-not $targetAbsolute.StartsWith($repoRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Target escapes repository: $targetAbsolute"
}

$tempRoot = (Resolve-Path -LiteralPath $env:TEMP).Path
$indexPath = Join-Path $tempRoot ("codex-git-index-{0}" -f [Guid]::NewGuid().ToString('N'))
$previousIndex = $env:GIT_INDEX_FILE

try {
    $env:GIT_INDEX_FILE = $indexPath
    Invoke-Git read-tree $BaseRef | Out-Null
    Invoke-Git add -- $TargetPath | Out-Null

    $staged = @(Invoke-Git diff --cached $BaseRef --name-only)
    if ($staged.Count -ne 1 -or $staged[0] -ne $TargetPath) {
        throw "Expected exactly '$TargetPath' in temporary index; got: $($staged -join ', ')"
    }

    $tree = (Invoke-Git write-tree | Select-Object -First 1).Trim()
    $commitArgs = @('commit-tree', $tree, '-p', $BaseRef, '-m', $Message)
    $commit = (Invoke-Git -Args $commitArgs | Select-Object -First 1).Trim()
    if ($commit -notmatch '^[0-9a-f]{40}$') {
        throw "Unexpected commit id: $commit"
    }

    Invoke-Git update-ref ("refs/heads/{0}" -f $Branch) $commit | Out-Null
    $files = @(Invoke-Git diff-tree --no-commit-id --name-status -r $commit)
    $parent = (Invoke-Git rev-parse ("{0}^" -f $commit) | Select-Object -First 1).Trim()

    [pscustomobject]@{
        repo = $repoRoot
        base_ref = $BaseRef
        parent = $parent
        branch = $Branch
        commit = $commit
        files = $files
    } | ConvertTo-Json -Depth 3
}
finally {
    if ($null -eq $previousIndex) {
        Remove-Item Env:GIT_INDEX_FILE -ErrorAction SilentlyContinue
    }
    else {
        $env:GIT_INDEX_FILE = $previousIndex
    }

    if (Test-Path -LiteralPath $indexPath) {
        $resolvedIndex = (Resolve-Path -LiteralPath $indexPath).Path
        if (-not $resolvedIndex.StartsWith($tempRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
            throw "Refusing to delete index outside TEMP: $resolvedIndex"
        }
        Remove-Item -LiteralPath $resolvedIndex -Force
    }
}
