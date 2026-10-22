param(
    [Parameter(Mandatory = $true)][string]$Repo,
    [Parameter(Mandatory = $true)][string]$TreeCommit,
    [Parameter(Mandatory = $true)][string]$FirstParent,
    [Parameter(Mandatory = $true)][string]$SecondParent,
    [Parameter(Mandatory = $true)][string]$ExpectedOld,
    [Parameter(Mandatory = $true)][string]$Branch,
    [Parameter(Mandatory = $true)][string]$Message
)

$ErrorActionPreference = 'Stop'

$tree = (& git -C $Repo rev-parse "$TreeCommit^{tree}").Trim()
if ($LASTEXITCODE -ne 0 -or -not $tree) {
    throw "Failed to resolve tree for $TreeCommit"
}

$commitArgs = @(
    '-C', $Repo,
    'commit-tree', $tree,
    '-p', $FirstParent,
    '-p', $SecondParent
)
$mergeCommit = ($Message | & git @commitArgs).Trim()
if ($LASTEXITCODE -ne 0 -or -not $mergeCommit) {
    throw 'git commit-tree failed'
}

& git -C $Repo update-ref "refs/heads/$Branch" $mergeCommit $ExpectedOld
if ($LASTEXITCODE -ne 0) {
    throw "Failed to update refs/heads/$Branch"
}

[pscustomobject]@{
    repo = $Repo
    branch = $Branch
    commit = $mergeCommit
    tree = $tree
    parents = @($FirstParent, $SecondParent)
} | ConvertTo-Json
