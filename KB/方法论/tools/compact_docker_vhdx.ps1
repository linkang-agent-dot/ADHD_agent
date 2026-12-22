# 压缩 Docker WSL 数据盘 vhdx（需管理员）。容器内删了文件宿主不回血，只能 diskpart compact。
# 用法（管理员 pwsh）：pwsh -File compact_docker_vhdx.ps1
# 跑完后 Docker 处于停止状态，有容器要用时，由普通权限会话重启 Docker Desktop（11-30 起 xiaohongshu-mcp 已删）。
# Claude 会话可直接调：Start-Process pwsh -Verb RunAs -Wait -ArgumentList '-NoProfile','-File',<本脚本>（用户只点 UAC）。11-30 实测 32.29G→3.66G。
$ErrorActionPreference = 'Stop'
$vhdx = 'E:\Docker\wsl\disk\docker_data.vhdx'

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) { Write-Host '需要管理员权限' -ForegroundColor Red; exit 1 }
if (-not (Test-Path $vhdx)) { Write-Host "找不到 $vhdx" -ForegroundColor Red; exit 1 }

$before = (Get-Item $vhdx).Length
Write-Host ("压缩前 {0:N2} GB" -f ($before/1GB))

Write-Host '停 Docker Desktop + WSL ...'
Get-Process 'Docker Desktop','com.docker.backend','com.docker.build','docker-sandbox' -EA SilentlyContinue | Stop-Process -Force
wsl --shutdown
Start-Sleep 8

# 确认 vhdx 锁已释放
$ok = $false
for ($i = 0; $i -lt 10; $i++) {
  try { $fs = [IO.File]::Open($vhdx, 'Open', 'Read', 'None'); $fs.Close(); $ok = $true; break } catch { Start-Sleep 3 }
}
if (-not $ok) { Write-Host 'vhdx 仍被占用，放弃（未做任何修改）' -ForegroundColor Red; exit 2 }

# Docker Desktop 的 vhdx 默认是稀疏文件，diskpart 直接报「不能是稀疏文件」（11-30 实测）。先去掉稀疏标记，只多占「逻辑大小 - 实占」那一点空间。
# 不靠匹配 fsutil 的提示文字（提权窗口里语言可能不同，11-30 实测匹配落空），一律直接去标记；文件本来不是稀疏时这一步无副作用。
Write-Host ('去稀疏标记前：' + ((fsutil sparse queryflag $vhdx) -join ' '))
fsutil sparse setflag $vhdx 0
if ($LASTEXITCODE -ne 0) { Write-Host "fsutil sparse setflag 失败 exit=$LASTEXITCODE，放弃（未压缩）" -ForegroundColor Red; exit 3 }
Write-Host ('去稀疏标记后：' + ((fsutil sparse queryflag $vhdx) -join ' '))

$dp = Join-Path $env:TEMP 'compact_docker_vhdx.txt'
@"
select vdisk file="$vhdx"
attach vdisk readonly
compact vdisk
detach vdisk
"@ | Set-Content -Path $dp -Encoding ascii
diskpart /s $dp
Remove-Item $dp -EA SilentlyContinue

$after = (Get-Item $vhdx).Length
Write-Host ("压缩后 {0:N2} GB，回收 {1:N2} GB" -f ($after/1GB), (($before-$after)/1GB)) -ForegroundColor Green
Write-Host 'Docker 已停止：回到 Claude 会话让它重启 Docker Desktop 并 docker start xiaohongshu-mcp'
