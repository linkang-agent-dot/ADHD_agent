# 钓鱼 3749 增量临时叠加到共享主仓（方案 B·B4）。leader 7f 11-10 批；只在 owner=本窗口时跑。
# 用法：pwsh -NoProfile -File apply_fishing_incr.ps1 -RunDir E:\X3FishingIncr_20261110\run_<HHmm>
# 前置（人工/bridge 先确认）：Unity 不在 Play、场景不脏；主仓 status -uall 回到 328 基线；空闲内存 ≥6G（不够先正常关 Unity）。
param(
    [Parameter(Mandatory)] [string]$RunDir,
    [string]$Repo = 'C:\x3-project',
    [string]$Candidate = 'dry/fishing-incr-onto-main',
    [string]$Stage = 'E:\X3FishingIncr_20261110',
    [string]$OwnerFile = 'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json',
    [string]$OwnerTag = 'claude-2e17a574'
)
$ErrorActionPreference = 'Stop'
$env:GIT_OPTIONAL_LOCKS = '0'; $env:PYTHONIOENCODING = 'utf-8'
$Tool = 'C:\ADHD_agent\KB\方法论\tools\x3_overlay_incr.py'
$Mat = $PSScriptRoot
function Step($m) { Write-Host ("[{0}] {1}" -f (Get-Date -Format HH:mm:ss), $m) -ForegroundColor Cyan }
function FreeGB { [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB, 2) }

# 0. owner 与基线
$owner = (Get-Content $OwnerFile -Raw -Encoding UTF8 | ConvertFrom-Json).current_owner
if ($owner -notmatch [regex]::Escape($OwnerTag)) { throw "共享 Unity owner 不是本窗口（当前：$owner），停" }
$n = (git -C $Repo status --porcelain -uall | Measure-Object).Count
Step "主仓 status -uall = $n；空闲内存 $(FreeGB)G"
if ($n -ne 328) { throw "status 不是 328 基线（$n），停，先报 leader" }
New-Item -ItemType Directory -Force $RunDir | Out-Null

# 1. 记录三服进程（exe + args；cwd 一律 server\Resource，见 KB X3受控整合与还原_步骤说明 末尾）
$procs = Get-CimInstance Win32_Process | Where-Object { $_.Name -in 'CenterServer.exe', 'GameServer.exe', 'MapServer.exe' -and $_.CommandLine -match [regex]::Escape("$Repo\server") } |
    ForEach-Object { [pscustomobject]@{ name = $_.Name; pid = $_.ProcessId; exe = $_.ExecutablePath; args = ($_.CommandLine -replace '^"?[^"\s]+\.exe"?\s*', '').Trim(); cwd = "$Repo\server\Resource" } }
if (($procs | Measure-Object).Count -ne 3) { throw "没找到正好 3 个本地服进程，停" }
$procs | ConvertTo-Json | Set-Content "$RunDir\servers.json" -Encoding UTF8
Step "三服进程已记录：$(($procs | ForEach-Object { "$($_.name)#$($_.pid)" }) -join ', ')"

# 2. snapshot：源文件原像 + 生成件/ProtoGen 原像 + 三份 bin ProtoGen 与 Hotfix\Debug 整目录镜像
$mirrors = @('Center', 'Game', 'Map') | ForEach-Object { "$Repo\server\${_}Server\bin\Debug\net8.0\Assets\Res\Config\ProtoGen" }
$mirrors += "$Repo\server\Resource\Hotfix\Debug"
$margs = @(); foreach ($m in $mirrors) { $margs += @('--mirror', $m) }
python -X utf8 $Tool snapshot --repo $Repo --run $RunDir --candidate $Candidate --extra "$Mat\extra_paths.txt" @margs
if ($LASTEXITCODE) { throw 'snapshot 失败' }

# 3. apply：源文件（在途 3 个文件三方合并，有冲突整体不写）
python -X utf8 $Tool apply --repo $Repo --run $RunDir --candidate $Candidate
if ($LASTEXITCODE) { throw 'apply 阻断（未写任何文件）' }

# 4. 协议：在主仓 client 上按现场输入重新生成；只允许 VersionControl.cs / fishingGame.cs 变化
$before = git -C $Repo status --porcelain -uall
& "$Repo\server\Tools\ProtogenCli\bin\Debug\net8.0\protogen-cli.exe" "$Repo\client" | Out-File "$RunDir\protogen.log" -Encoding utf8
if ($LASTEXITCODE) { throw 'protogen-cli 失败（源文件已叠加，跑 restore_fishing_incr.ps1 回退）' }
$after = git -C $Repo status --porcelain -uall
$newDirty = Compare-Object $before $after | Where-Object SideIndicator -eq '=>' | ForEach-Object { $_.InputObject.Substring(3) }
$allowed = Get-Content "$Mat\extra_paths.txt"
$unexpected = $newDirty | Where-Object { $_ -notin $allowed }
if ($unexpected) { $unexpected | Set-Content "$RunDir\protogen_unexpected.txt"; throw "协议生成改到了预期外的文件（见 protogen_unexpected.txt），跑 restore 回退" }
Get-Content "$Mat\extra_paths.txt" | Select-Object -First 5 | Set-Content "$RunDir\record_proto.txt"
python -X utf8 $Tool record --repo $Repo --run $RunDir --paths "$RunDir\record_proto.txt"
Select-String -Path "$Repo\client\Assets\Scripts\CSShared\Common\Version\VersionControl.cs" -Pattern 'MESSAGE_VERSION =|MESSAGE_FILE_MD5 =' | ForEach-Object { Step $_.Line.Trim() }

# 5. ProtoGen：只喂 45 个变化文件到四份（client + 三个 bin；server\Resource 那份是 junction→client）
$changed = Get-Content "$Mat\protogen_changed.txt"
$targets = @("$Repo\client") + ($mirrors[0..2] | ForEach-Object { Split-Path (Split-Path (Split-Path (Split-Path $_))) })
foreach ($rel in $changed) {
    $src = Join-Path "$Stage\staged_protogen" ($rel -replace '^Assets/Res/Config/ProtoGen/', '')
    foreach ($t in $targets) { $dst = Join-Path $t $rel; New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null; Copy-Item $src $dst -Force }
}
$changed | ForEach-Object { "client/$_" } | Set-Content "$RunDir\record_protogen.txt"
python -X utf8 $Tool record --repo $Repo --run $RunDir --paths "$RunDir\record_protogen.txt"
foreach ($t in $targets) {
    $h = (Get-FileHash (Join-Path $t 'Assets\Res\Config\ProtoGen\AllTableDataMd5.txt') -Algorithm MD5).Hash
    Step "ProtoGen md5 清单 $t → $h"
}

# 6. 三服：停 → 三个 Hotfix 串行编译 → 原 exe+args、cwd=server\Resource 重启
Step "停三服；空闲内存 $(FreeGB)G（编译需 ≥6G）"
$procs | ForEach-Object { Stop-Process -Id $_.pid -Force -ErrorAction SilentlyContinue }
foreach ($p in 'GameServer.Hotfix', 'CenterServer.Hotfix', 'MapServer.Hotfix') {
    dotnet build "$Repo\server\$p" -m:1 -p:UseSharedCompilation=false -nologo -v:q *> "$RunDir\build_$p.log"
    if ($LASTEXITCODE) { throw "$p 编译失败（见 build_$p.log），跑 restore 回退" }
    Step "$p 0 错"
}
foreach ($p in ($procs | Sort-Object { @{ 'CenterServer.exe' = 0; 'GameServer.exe' = 1; 'MapServer.exe' = 2 }[$_.name] })) {
    Start-Process -FilePath $p.exe -ArgumentList $p.args -WorkingDirectory $p.cwd -WindowStyle Hidden
    Start-Sleep -Seconds 20
}
Step '三服已按原命令重启（cwd=server\Resource）；看 server\Resource\logs 三份日志的 Start Success 与 tables reloaded'
Step '下一步（bridge 手动）：Unity 导入新 .cs（AssetDatabase.ImportAsset ForceUpdate）→ Refresh → Console 0 error → 核客户端协议版本与服务端一致；共享Unity json 写「协议已变，其他窗口禁用」'
