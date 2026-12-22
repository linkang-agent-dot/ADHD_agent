# 钓鱼 3749 增量叠加的一键回退（方案 B·B5）：回到开工 snapshot 的 328 基线。
# 用法：pwsh -NoProfile -File restore_fishing_incr.ps1 -RunDir <apply 用的同一个 RunDir> [-ForcePaths <放行清单>]
# 前置（bridge 先做）：Unity 退出 Play；GM 建的钓鱼服务端活动实体用 REPL ForceEndAndDeleteServerActivity 删掉。
param(
    [Parameter(Mandatory)] [string]$RunDir,
    [string]$Repo = 'C:\x3-project',
    [string]$ForcePaths
)
$ErrorActionPreference = 'Stop'
$env:GIT_OPTIONAL_LOCKS = '0'; $env:PYTHONIOENCODING = 'utf-8'
$Tool = 'C:\ADHD_agent\KB\方法论\tools\x3_overlay_incr.py'
function Step($m) { Write-Host ("[{0}] {1}" -f (Get-Date -Format HH:mm:ss), $m) -ForegroundColor Cyan }
$procs = Get-Content "$RunDir\servers.json" -Raw -Encoding UTF8 | ConvertFrom-Json

# 1. 停三服（按 exe 路径找当前进程，叠加期间重启过 PID 会变）
Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -in $procs.exe } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Step '三服已停'

# 2. 源文件 / 生成件 / ProtoGen 写回原像；bin ProtoGen 与 Hotfix\Debug 整目录镜像回原；最后比 status 原始字节
$extra = @(); if ($ForcePaths) { $extra = @('--force-paths', $ForcePaths) }
python -X utf8 $Tool restore --repo $Repo --run $RunDir @extra
$restoreRc = $LASTEXITCODE

# 3. 用还原后的在途源码重编三个 Hotfix（Hotfix\Debug 镜像可能与在途源码不一致，以当前源码重编为准）
foreach ($p in 'GameServer.Hotfix', 'CenterServer.Hotfix', 'MapServer.Hotfix') {
    dotnet build "$Repo\server\$p" -m:1 -p:UseSharedCompilation=false -nologo -v:q *> "$RunDir\restore_build_$p.log"
    if ($LASTEXITCODE) { throw "$p 还原后编译失败（见 restore_build_$p.log），停，报 leader" }
    Step "$p 0 错"
}

# 4. 按原命令 + cwd=server\Resource 重启
foreach ($p in ($procs | Sort-Object { @{ 'CenterServer.exe' = 0; 'GameServer.exe' = 1; 'MapServer.exe' = 2 }[$_.name] })) {
    Start-Process -FilePath $p.exe -ArgumentList $p.args -WorkingDirectory $p.cwd -WindowStyle Hidden
    Start-Sleep -Seconds 20
}
Step '三服已按原命令重启'

# 5. 终检
python -X utf8 $Tool verify --repo $Repo --run $RunDir
if ($LASTEXITCODE -or $restoreRc) { throw 'status 未回到基线（见上），停，报 leader；不要再跑第二遍 restore 覆盖' }
Select-String -Path "$Repo\client\Assets\Scripts\CSShared\Common\Version\VersionControl.cs" -Pattern 'MESSAGE_VERSION =' | ForEach-Object { Step $_.Line.Trim() }
Step '下一步（bridge 手动）：Unity Refresh（删掉的新文件要再 Refresh 一次）→ Console 0 error → 协议回到基线版本；共享Unity json 交回 available 并写 history'
