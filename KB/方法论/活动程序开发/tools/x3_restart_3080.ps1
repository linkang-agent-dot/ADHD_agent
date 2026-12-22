# x3_restart_3080.ps1 —— 一键重启本机 3080 本地服（game + map）
#
# 为什么要这个：3080 是 isolated build，**目录里没有启动脚本**，重启只能照抄进程命令行。
# 每次手工做要：查进程 → 抄两条命令行 → 停 → 起 → 验起服标记 → 验端口，六步。
# 本脚本把这六步收成一条命令，且**命令行从活着的进程里现读**，不写死路径 —— 因为
# build 目录名带日期（x3-3080-supreme-set-20260826 这种），每次新建 build 都会变。
#
# 用法：
#   powershell -File x3_restart_3080.ps1              # 重启 game+map
#   powershell -File x3_restart_3080.ps1 -Only game   # 只重启 game
#   powershell -File x3_restart_3080.ps1 -WhatIf      # 只看会做什么，不动手
#
# 🪤 四个坑（都已处理）
# 1. 必须**先停 map 后停 game**、**先起 game 后起 map**（map 依赖 game 的节点）
# 2. 起服要 -WorkingDirectory 到各自子目录，否则日志相对路径 logs/xxx.log 落错地方
# 3. 起完必须验 `Server Start Success` 的**时间戳是新的**——只看"有这行"会命中上次启动的
# 4. ★停完必须等 **etcd 服务发现里的 NodeID 注册过期**（实测 4 秒不够）。太快重起会报
#    `NodeID 3080 already used, holder is {...}` → `InitDiscovery Failed` → `Server Start Failed`，
#    而 **stderr 是空的**（错误只进 stdout 日志），光看 stderr 会以为起成功了。
#    本脚本停完等 $StopWait 秒（默认 25），并且**轮询到端口真的关掉**再起。

param(
    [ValidateSet('both','game','map')] [string]$Only = 'both',
    [int]$StopWait = 25,          # 停完等 etcd 释放 NodeID 的秒数（实测 4 秒不够，会 NodeID already used）
    [switch]$WhatIf
)
$ErrorActionPreference = 'Stop'

function Get-X3Procs {
    Get-CimInstance Win32_Process -Filter "Name='dotnet.exe'" |
        Where-Object { $_.CommandLine -match 'x3-3080-[^\\]*\\(game|map)\\(Game|Map)Server\.dll' } |
        ForEach-Object {
            $kind = if ($_.CommandLine -like '*MapServer.dll*') { 'map' } else { 'game' }
            # 从命令行切出 dll 路径与其后的参数
            $m = [regex]::Match($_.CommandLine, '"?(?<dll>[A-Za-z]:\\[^"]*?(Game|Map)Server\.dll)"?\s*(?<args>.*)$')
            [pscustomobject]@{
                Pid  = $_.ProcessId
                Kind = $kind
                Dll  = $m.Groups['dll'].Value
                Args = $m.Groups['args'].Value.Trim()
                Base = Split-Path (Split-Path $m.Groups['dll'].Value -Parent) -Parent
            }
        }
}

$procs = @(Get-X3Procs)
if ($procs.Count -eq 0) { Write-Host "  没找到在跑的 3080 进程（game/map 都不在）。本脚本只能重启，不能冷启。" ; exit 1 }

$base = ($procs | Select-Object -First 1).Base
Write-Host "  build: $base"
foreach ($p in $procs) { Write-Host ("  发现 {0,-4} pid={1}" -f $p.Kind, $p.Pid) }

$targets = if ($Only -eq 'both') { @('game','map') } else { @($Only) }
$plan = $procs | Where-Object { $targets -contains $_.Kind }
if ($plan.Count -eq 0) { Write-Host "  指定的 -Only $Only 没有对应进程"; exit 1 }

if ($WhatIf) {
    Write-Host "`n  [WhatIf] 会执行："
    foreach ($p in ($plan | Sort-Object { if ($_.Kind -eq 'map') {0} else {1} })) { Write-Host "    停 $($p.Kind) pid=$($p.Pid)" }
    foreach ($p in ($plan | Sort-Object { if ($_.Kind -eq 'game') {0} else {1} })) { Write-Host "    起 $($p.Kind): dotnet $($p.Dll) $($p.Args)" }
    exit 0
}

# 记下重启前各服最后一次 Start Success 的时间，用于"新启动"判据
$logOf  = @{ game = Join-Path $base 'game\logs'; map = Join-Path $base 'map\logs' }
$before = @{}
foreach ($p in $plan) {
    $f = Get-ChildItem $logOf[$p.Kind] -Filter "$($p.Kind)-3080.*.log" -ErrorAction SilentlyContinue |
         Sort-Object LastWriteTime -Descending | Select-Object -First 1
    $before[$p.Kind] = if ($f) { (Select-String -Path $f.FullName -SimpleMatch 'Server Start Success' | Select-Object -Last 1).Line } else { $null }
}

# ---- 停：map 先 ----
Write-Host "`n  停进程（map 先）"
foreach ($p in ($plan | Sort-Object { if ($_.Kind -eq 'map') {0} else {1} })) {
    Stop-Process -Id $p.Pid -Force -ErrorAction SilentlyContinue
    Write-Host "    停了 $($p.Kind) pid=$($p.Pid)"
}
# 等 etcd 里的 NodeID 注册过期。只 sleep 固定秒数不保险 —— 先轮询端口真的关掉，再补足 $StopWait。
$portOf = @{ game = 26080; map = 26081 }
foreach ($p in $plan) {
    foreach ($try in 1..15) {
        $closed = $true
        try { $c = New-Object Net.Sockets.TcpClient; $c.Connect('127.0.0.1', $portOf[$p.Kind]); $c.Close(); $closed = $false } catch { }
        if ($closed) { break }
        Start-Sleep -Seconds 1
    }
}
Write-Host "    等 etcd 释放 NodeID（${StopWait}s）..."
Start-Sleep -Seconds $StopWait

# ---- 起：game 先 ----
Write-Host "  起进程（game 先）"
$i = 0
foreach ($p in ($plan | Sort-Object { if ($_.Kind -eq 'game') {0} else {1} })) {
    $i++
    $wd  = Split-Path $p.Dll -Parent
    $sfx = "restart-auto"
    Start-Process -FilePath "C:\Program Files\dotnet\dotnet.exe" `
        -ArgumentList (@($p.Dll) + ($p.Args -split '\s+')) `
        -WorkingDirectory $wd `
        -RedirectStandardOutput (Join-Path $base "$($p.Kind)-stdout-$sfx.log") `
        -RedirectStandardError  (Join-Path $base "$($p.Kind)-stderr-$sfx.log")
    Write-Host "    起了 $($p.Kind)"
    if ($i -lt $plan.Count) { Start-Sleep -Seconds 12 }
}
Start-Sleep -Seconds 12

# ---- 验：Start Success 必须是新的一行 ----
Write-Host "`n  验收"
$fail = 0
foreach ($p in $plan) {
    $f = Get-ChildItem $logOf[$p.Kind] -Filter "$($p.Kind)-3080.*.log" -ErrorAction SilentlyContinue |
         Sort-Object LastWriteTime -Descending | Select-Object -First 1
    $now = if ($f) { (Select-String -Path $f.FullName -SimpleMatch 'Server Start Success' | Select-Object -Last 1).Line } else { $null }
    if ($now -and $now -ne $before[$p.Kind]) {
        Write-Host ("    {0,-4} ✅ 新的 Start Success: {1}" -f $p.Kind, $now.Substring(0, [Math]::Min(23, $now.Length)))
    } else {
        # 起失败的真因通常在 **stdout** 而非 stderr（stderr 常是空的）
        $so = Join-Path $base "$($p.Kind)-stdout-restart-auto.log"
        $why = ''
        if (Test-Path $so) {
            $tail = Get-Content $so -Tail 40 -ErrorAction SilentlyContinue
            if ($tail -match 'NodeID \d+ already used') { $why = '（NodeID 还被旧进程占着 → 加大 -StopWait 重试）' }
            elseif ($tail -match 'Server Start Failed') { $why = '（Server Start Failed，看 stdout 尾部）' }
        }
        Write-Host ("    {0,-4} 🔴 没等到新的 Start Success {1}" -f $p.Kind, $why)
        Write-Host ("         stdout: {0}" -f $so)
        $fail++
    }
}
foreach ($t in @(@{p=26080;n='game 3080'}, @{p=26081;n='map 3081'}, @{p=23065;n='center 65'})) {
    $ok = $false
    foreach ($try in 1..4) {
        try { $c = New-Object Net.Sockets.TcpClient; $c.Connect('127.0.0.1', $t.p); $c.Close(); $ok = $true; break }
        catch { Start-Sleep -Seconds 2 }
    }
    Write-Host ("    {0,-12} {1}" -f $t.n, $(if ($ok) { '✅ 端口通' } else { '🔴 端口不通' }))
    if (-not $ok -and $t.p -ne 23065) { $fail++ }
}
exit $(if ($fail) { 1 } else { 0 })
