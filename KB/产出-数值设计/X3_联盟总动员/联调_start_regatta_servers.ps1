param([switch]$NoCenter, [switch]$CenterOnly)
# 公会远航赛联调：主仓 C:\x3-project 起 Center 65 / Game 3080 / Map 3081（cwd = 各自 bin，照 10-08 原进程命令行）
# Game 停服后节点租约没过期会 NodeID already used → Start Failed：自动等 30s 重试（最多 4 次）
$s = "C:\x3-project\server"
function Wait-Success($log, $since, $sec) {
    $deadline = (Get-Date).AddSeconds($sec)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep 3
        if (Test-Path $log) {
            $hit = Select-String -Path $log -Pattern "Server Start Success|Server Start Failed|already used" | Where-Object { ([datetime]$_.Line.Substring(0, 19)) -ge $since } | Select-Object -Last 1
            if ($hit) { return $hit.Line.Substring(0, [Math]::Min(140, $hit.Line.Length)) }
        }
    }
    return "TIMEOUT $log"
}
function Start-Srv($exe, $argv, $dir, $err) {
    Start-Process -FilePath "$dir\$exe" -ArgumentList $argv -WorkingDirectory $dir -WindowStyle Hidden -RedirectStandardError "$env:TEMP\$err"
}
$day = (Get-Date).ToString("yyyyMMdd")
$cDir = "$s\CenterServer\bin\Debug\net8.0"
$gDir = "$s\GameServer\bin\Debug\net8.0"
$mDir = "$s\MapServer\bin\Debug\net8.0"
if (-not $NoCenter) {
    for ($try = 1; $try -le 4; $try++) {
        $t = (Get-Date).AddSeconds(-2)
        Start-Srv "CenterServer.exe" "-sid 65 -nid 65 -e local -ll debug -lf logs/center-65.log" $cDir "regatta_center_err.log"
        $c = Wait-Success "$cDir\logs\center-65.$day.log" $t 120
        if ($c -notmatch "Failed|already used|TIMEOUT") { break }
        "center try $try failed, retry in 30s: $c"
        Get-Process CenterServer -ErrorAction SilentlyContinue | Stop-Process -Force
        Start-Sleep 30
    }
    "center: " + $c
}
if ($CenterOnly) { return }
for ($try = 1; $try -le 4; $try++) {
    $t = (Get-Date).AddSeconds(-2)
    Start-Srv "GameServer.exe" "-sid 3080 -nid 3080 -csid 65 -e local -ll debug -lf logs/game-3080.log" $gDir "regatta_game_err.log"
    $g = Wait-Success "$gDir\logs\game-3080.$day.log" $t 150
    if ($g -notmatch "Failed|already used|TIMEOUT") { break }
    "game try $try failed, retry in 30s: $g"
    Get-Process GameServer -ErrorAction SilentlyContinue | Stop-Process -Force
    Start-Sleep 30
}
"game: " + $g
$t = (Get-Date).AddSeconds(-2)
Start-Srv "MapServer.exe" "-sid 3080 -nid 3081 -csid 65 -e local -ll debug -lf logs/map-3080.log" $mDir "regatta_map_err.log"
"map: " + (Wait-Success "$mDir\logs\map-3080.$day.log" $t 150)
