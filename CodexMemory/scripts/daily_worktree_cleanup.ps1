param(
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'

$mutex = [System.Threading.Mutex]::new($false, 'Local\CodexDailyWorktreeCleanup')
$hasLock = $false

try {
    $hasLock = $mutex.WaitOne(0)
    if (-not $hasLock) {
        Write-Output '[SKIP] CodexDailyWorktreeCleanup is already running.'
        exit 0
    }

    $scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
    $promptPath = Join-Path $scriptRoot 'daily_worktree_cleanup_prompt.md'
    $codexPath = 'C:\Users\linkang\AppData\Roaming\npm\codex.ps1'
    $logRoot = 'C:\ADHD_agent\CodexMemory\logs\worktree-cleanup'

    if (-not (Test-Path -LiteralPath $promptPath)) {
        throw "Prompt file missing: $promptPath"
    }
    if (-not (Test-Path -LiteralPath $codexPath)) {
        throw "Codex CLI missing: $codexPath"
    }

    New-Item -ItemType Directory -Force -Path $logRoot | Out-Null

    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $mode = if ($DryRun) { 'dryrun' } else { 'run' }
    $logPath = Join-Path $logRoot "$stamp-$mode.log"
    $lastMessagePath = Join-Path $logRoot "$stamp-$mode-final.md"
    $reportRoot = 'C:\ADHD_agent\CodexMemory\logs'
    $reportName = if ($DryRun) { "daily_worktree_cleanup_$(Get-Date -Format 'yyyyMMdd')-dryrun.md" } else { "daily_worktree_cleanup_$(Get-Date -Format 'yyyyMMdd').md" }
    $stableReportPath = Join-Path $reportRoot $reportName

    $prompt = Get-Content -LiteralPath $promptPath -Raw -Encoding UTF8
    if ($DryRun) {
        $prompt += "`n`n## 本次额外限制：DRY-RUN`n只做盘点和判断，不提交、不推送、不恢复文件、不移除 worktree、不 prune。输出若正式运行会执行的精确清单。`n"
    }

    $output = $prompt | & $codexPath `
        --sandbox danger-full-access `
        --ask-for-approval never `
        exec `
        --ephemeral `
        --skip-git-repo-check `
        --color never `
        -C 'C:\Users\linkang' `
        --add-dir 'C:\x3-project' `
        --add-dir 'C:\X3\gdconfig' `
        --add-dir 'C:\ADHD_agent' `
        --output-last-message $lastMessagePath `
        - 2>&1

    $exitCode = $LASTEXITCODE
    $output | Tee-Object -FilePath $logPath
    # The child Codex is instructed to write the full report to the stable path.
    # Keep a discoverable fallback if it only produced --output-last-message.
    if ((Test-Path -LiteralPath $lastMessagePath) -and (-not (Test-Path -LiteralPath $stableReportPath))) {
        Copy-Item -LiteralPath $lastMessagePath -Destination $stableReportPath
    }
    Write-Output "[RESULT] exit=$exitCode log=$logPath final=$lastMessagePath report=$stableReportPath"
    exit $exitCode
}
finally {
    if ($hasLock) {
        $mutex.ReleaseMutex()
    }
    $mutex.Dispose()
}
