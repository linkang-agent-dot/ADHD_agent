# Installs the awm command line (part of the awm agent skill).
#
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File install.ps1
#            [-Source auto|gitlab|coordinator] [-InstallDir <dir>] [-NoPathUpdate]
#            [-Repos <git url>,...] [-Coordinator https://host] [-Fingerprint <sha256>]
#
# The coordinator is normally https://awm.tap4fun.com with a company certificate: leave the fingerprint out and the
# certificate is checked against the system trust store, like a browser.
#
# Where the program comes from (the defaults are in ../awm.json):
#   gitlab       a shallow git clone of the "releases" branch of the awm repository, using the git authentication you
#                already use for it (your SSH key, or Git Credential Manager for HTTPS): no extra token. Tries each URL
#                in "repos" in turn and never prompts (GIT_TERMINAL_PROMPT=0, ssh BatchMode).
#   coordinator  https://<coordinator>/dist/. With a fingerprint, only that certificate is accepted (a self-signed
#                coordinator, no CA needed); without one, the usual certificate check against the system trust store.
#   auto         gitlab first, then the coordinator (the default).
# Either way the program is checked against the .sha256 published next to it. Installs to
# %LOCALAPPDATA%\awm\bin\awm.exe and adds that directory to the user PATH (new terminals only). Prints one JSON line:
#   {"awm": "<full path>", "version": "...", "source": "gitlab|coordinator", "from": "<repo url or coordinator>",
#    "pathUpdated": true|false, "coordinator": "...", "login": "<command>"}
#
# This file is ASCII only on purpose: Windows PowerShell 5.1 reads scripts without a BOM in the ANSI code page.
param(
    [ValidateSet('auto', 'gitlab', 'coordinator')][string]$Source = 'auto',
    [string]$Coordinator,
    [string]$Fingerprint,
    [string[]]$Repos,
    [string]$InstallDir,
    [switch]$NoPathUpdate
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$cfgPath = Join-Path (Split-Path -Parent $PSScriptRoot) 'awm.json'
$cfg = $null
if (Test-Path $cfgPath) { $cfg = [IO.File]::ReadAllText($cfgPath) | ConvertFrom-Json }
if (-not $Coordinator -and $cfg) { $Coordinator = $cfg.coordinator }
if (-not $Fingerprint -and $cfg) { $Fingerprint = $cfg.fingerprint }
if ($null -eq $Fingerprint) { $Fingerprint = '' }
if (-not $Repos -and $cfg -and $cfg.repos) { $Repos = @($cfg.repos) }
# powershell -File passes a,b as one string: split it
$Repos = @($Repos | ForEach-Object { "$_" -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
$branch = 'releases'
if ($cfg -and $cfg.releaseBranch) { $branch = $cfg.releaseBranch }
if (-not $InstallDir) { $InstallDir = Join-Path $env:LOCALAPPDATA 'awm\bin' }
$Coordinator = "$Coordinator".TrimEnd('/')
$Fingerprint = (("$Fingerprint" -replace '^sha256:', '') -replace '[:\s]', '').ToLowerInvariant()

$arch = 'amd64'
if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64' -or $env:PROCESSOR_ARCHITEW6432 -eq 'ARM64') { $arch = 'arm64' }
$name = "awm-windows-$arch.exe"

if (-not ('AwmInstall' -as [type])) {
    # C# helper: pinned download and SHA-256 without depending on PowerShell modules (Get-FileHash is a module
    # function that Windows PowerShell 5.1 fails to load when PSModulePath lists PowerShell 7 paths first, which
    # happens when it is started from pwsh). HttpWebRequest compiles on both .NET Framework (Windows PowerShell 5.1)
    # and .NET (PowerShell 7) without extra assembly references; it is obsolete on .NET, hence the pragma.
    Add-Type -IgnoreWarnings -TypeDefinition @'
#pragma warning disable SYSLIB0014
using System;
using System.IO;
using System.Net;
using System.Runtime.InteropServices;
using System.Security.Cryptography;

public static class AwmInstall {
    // Downloads url to path, accepting only the server certificate whose DER encoding has this SHA-256.
    public static void Download(string url, string fingerprint, string path) {
        var req = (HttpWebRequest)WebRequest.Create(url);
        req.Proxy = null;
        req.Timeout = 60000;
        req.ReadWriteTimeout = 300000;
        // an empty fingerprint means the coordinator uses a company certificate: keep the normal check against the
        // system trust store (HttpWebRequest does that when the callback is left unset)
        if (fingerprint.Length > 0) {
            req.ServerCertificateValidationCallback = (sender, cert, chain, errors) => cert != null && Sha256Hex(cert.GetRawCertData()) == fingerprint;
        }
        using (var resp = (HttpWebResponse)req.GetResponse())
        using (var body = resp.GetResponseStream())
        using (var file = File.Create(path)) {
            body.CopyTo(file);
        }
    }

    public static string Sha256File(string path) {
        using (var sha = SHA256.Create())
        using (var file = File.OpenRead(path)) {
            return Hex(sha.ComputeHash(file));
        }
    }

    static string Sha256Hex(byte[] data) {
        using (var sha = SHA256.Create()) {
            return Hex(sha.ComputeHash(data));
        }
    }

    static string Hex(byte[] data) {
        return BitConverter.ToString(data).Replace("-", "").ToLowerInvariant();
    }

    [DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    static extern IntPtr SendMessageTimeout(IntPtr hWnd, uint msg, UIntPtr wParam, string lParam, uint flags, uint timeout, out UIntPtr result);

    // Tells running programs (Explorer) that the environment changed, so that new terminals see the new PATH.
    public static void BroadcastEnvironmentChange() {
        UIntPtr result;
        SendMessageTimeout((IntPtr)0xffff, 0x001A, UIntPtr.Zero, "Environment", 0x0002, 5000, out result);
    }
}
'@
}

New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
$target = Join-Path $InstallDir 'awm.exe'
$tmp = "$target.download"
$sumFile = "$target.sha256.download"
$script:notes = @()

# Takes the program and its checksum from the releases branch with git; returns the repo URL that worked.
function Get-FromGitLab {
    $ErrorActionPreference = 'Continue' # git writes to stderr; with Stop, Windows PowerShell 5.1 would throw on it
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        $script:notes += 'git is not installed'
        return $null
    }
    if (-not $Repos) {
        $script:notes += 'no repository in awm.json'
        return $null
    }
    $savedPrompt, $savedSsh = $env:GIT_TERMINAL_PROMPT, $env:GIT_SSH_COMMAND
    $env:GIT_TERMINAL_PROMPT = '0'
    if (-not $env:GIT_SSH_COMMAND -and -not "$(& git config --get core.sshCommand 2>$null)") {
        $env:GIT_SSH_COMMAND = 'ssh -o BatchMode=yes -o ConnectTimeout=20'
    }
    try {
        foreach ($url in $Repos) {
            $dir = Join-Path ([IO.Path]::GetTempPath()) ('awm-release-' + [Guid]::NewGuid().ToString('N'))
            try {
                $out = & git -c core.autocrlf=false clone --quiet --depth 1 --single-branch --branch $branch $url $dir 2>&1
                $ok = $LASTEXITCODE -eq 0
                if ($ok -and (Test-Path (Join-Path $dir $name)) -and (Test-Path (Join-Path $dir "$name.sha256"))) {
                    Copy-Item -Force (Join-Path $dir "$name.sha256") $sumFile
                    Copy-Item -Force (Join-Path $dir $name) $tmp
                    return $url
                }
                if ($ok) {
                    $script:notes += "$url has no $name on branch $branch"
                } else {
                    # Windows PowerShell 5.1 wraps git's stderr lines in error records: take their messages
                    $lines = @($out | ForEach-Object { if ($_ -is [System.Management.Automation.ErrorRecord]) { $_.Exception.Message } else { "$_" } } |
                        ForEach-Object { "$_".Trim() } | Where-Object { $_ })
                    $reason = $lines | Where-Object { $_ -match '^(fatal|error|remote):' } | Select-Object -Last 1
                    if (-not $reason) { $reason = $lines | Select-Object -Last 1 }
                    $script:notes += "git clone $url failed: $reason"
                }
            } finally {
                Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue
            }
        }
    } finally {
        $env:GIT_TERMINAL_PROMPT, $env:GIT_SSH_COMMAND = $savedPrompt, $savedSsh
    }
    return $null
}

# Downloads the program and its checksum from the coordinator (pinned to the certificate when a fingerprint is given).
function Get-FromCoordinator {
    if ($Coordinator -notmatch '^https://[^/]+$' -or ($Fingerprint -and $Fingerprint -notmatch '^[0-9a-f]{64}$')) {
        $script:notes += 'no usable coordinator address and fingerprint'
        return $null
    }
    # Windows PowerShell 5.1 runs on .NET Framework, which may not offer TLS 1.2 by default
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    try {
        [AwmInstall]::Download("$Coordinator/dist/$name.sha256", $Fingerprint, $sumFile)
        [AwmInstall]::Download("$Coordinator/dist/$name", $Fingerprint, $tmp)
        return $Coordinator
    } catch {
        # the useful reason is at the bottom of the exception chain
        $e = $_.Exception
        $all = @()
        while ($e) { $all += $e.Message; $msg = $e.Message; $e = $e.InnerException }
        if (($all -join ' ') -match 'trust relationship|SSL|certificate') {
            $script:notes += "the coordinator's certificate does not match the fingerprint (wrong coordinator, or its certificate was renewed and the skill needs the new fingerprint): $msg"
        } else {
            $script:notes += "download from $Coordinator/dist/$name failed: $msg"
        }
        return $null
    }
}

# named $via: PowerShell variable names ignore case, so a lowercase twin of the -Source parameter would hit its ValidateSet
$via, $from = $null, $null
try {
    if ($Source -eq 'auto' -or $Source -eq 'gitlab') {
        $from = Get-FromGitLab
        if ($from) { $via = 'gitlab' }
    }
    if (-not $via -and ($Source -eq 'auto' -or $Source -eq 'coordinator')) {
        $from = Get-FromCoordinator
        if ($from) { $via = 'coordinator' }
    }
    if (-not $via) { throw "could not get awm: $($script:notes -join '; ')" }
    $expected = (("$([IO.File]::ReadAllText($sumFile))".Trim() -split '\s+')[0]).ToLowerInvariant()
    if ($expected -notmatch '^[0-9a-f]{64}$') { throw "bad checksum file for $name from $from" }
    $actual = [AwmInstall]::Sha256File($tmp)
    if ($actual -ne $expected) { throw "checksum mismatch for $name from $from (expected $expected, got $actual)" }
    if (Test-Path $target) {
        # a running awm.exe can be renamed but not replaced
        Remove-Item -Force "$target.old" -ErrorAction SilentlyContinue
        Move-Item -Force $target "$target.old"
    }
    Move-Item -Force $tmp $target
    Remove-Item -Force "$target.old" -ErrorAction SilentlyContinue
} finally {
    Remove-Item -Force $tmp, $sumFile -ErrorAction SilentlyContinue
}

$pathUpdated = $false
if (-not $NoPathUpdate) {
    # Read the user PATH as stored (keeping %VARIABLES%) and write it back as REG_EXPAND_SZ
    $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
    try {
        $raw = [string]$key.GetValue('Path', '', [Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
        $parts = @($raw -split ';' | Where-Object { $_ -ne '' })
        $want = $InstallDir.TrimEnd('\')
        $present = @($parts | Where-Object { [Environment]::ExpandEnvironmentVariables($_).TrimEnd('\') -ieq $want })
        if ($present.Count -eq 0) {
            $key.SetValue('Path', ((@($parts) + $InstallDir) -join ';'), [Microsoft.Win32.RegistryValueKind]::ExpandString)
            [AwmInstall]::BroadcastEnvironmentChange()
            $pathUpdated = $true
        }
    } finally {
        $key.Close()
    }
}

# Remember the coordinator in the client config (no token yet): a plain `awm login` then works without args.
$configPath = if ($env:AWM_CONFIG) { $env:AWM_CONFIG } else { Join-Path ([Environment]::GetFolderPath('UserProfile')) '.awm\config.json' }
$config = $null
if (Test-Path -LiteralPath $configPath) {
    try { $config = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json } catch { $config = $null }
}
$configured = $config -and ($config.PSObject.Properties.Name -contains 'coordinator') -and $config.coordinator
if (-not $configured -and $Coordinator) {
    $entry = [ordered]@{ coordinator = $Coordinator }
    if ($Fingerprint) { $entry.fingerprint = $Fingerprint }
    if ($config) {
        foreach ($p in $config.PSObject.Properties) {
            if ($p.Name -ne 'coordinator' -and $p.Name -ne 'fingerprint') { $entry[$p.Name] = $p.Value }
        }
    }
    $dir = Split-Path -Parent $configPath
    if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    # no BOM: Go's JSON decoder rejects it
    [IO.File]::WriteAllText($configPath, ($entry | ConvertTo-Json), (New-Object System.Text.UTF8Encoding($false)))
}

$version = "$(& $target version 2>$null | Select-Object -First 1)"
$json = [ordered]@{ awm = $target; version = $version; source = $via; from = $from; pathUpdated = $pathUpdated; coordinator = $Coordinator;
    login = "`"$target`" login --json" } | ConvertTo-Json -Compress
# keep stdout ASCII: the console code page may not be UTF-8
[regex]::Replace($json, '[^\x00-\x7F]', { param($m) '\u{0:x4}' -f [int][char]$m.Value })
