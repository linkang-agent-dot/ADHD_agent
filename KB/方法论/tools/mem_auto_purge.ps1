# 内存自动清理（计划任务 ClaudeMemAutoPurge，每 2 小时）
# 只清「确定无效」的：explorer /factory 残留进程（文件夹窗口早关、进程没退，每个 ~140M，12-18 一次攒了 38 个 5.3G）。
# 判定：命令行含 /factory,{75dff2b7 + 存活 >2h + 没有任何可见顶层窗口。桌面主进程（无 /factory）永不动。
# 规则 2：tail -f / grep --line-buffered 存活 >24h 的 Monitor 残留管道。
# 其他只报告不动：WindowsTerminal >6G、提交 >85%、E <3G、>3 天的本地预览服务（http.server/rangesrv）。
# 用法：powershell -NoProfile -ExecutionPolicy Bypass -File mem_auto_purge.ps1 [-DryRun]
param([switch]$DryRun, [int]$MinAgeHours = 2)
$ErrorActionPreference = 'SilentlyContinue'

Add-Type @"
using System; using System.Runtime.InteropServices; using System.Collections.Generic;
public static class WinEnum {
  delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  public static HashSet<uint> VisiblePids() {
    var s = new HashSet<uint>();
    EnumWindows((h, l) => { if (IsWindowVisible(h)) { uint p; GetWindowThreadProcessId(h, out p); s.Add(p); } return true; }, IntPtr.Zero);
    return s;
  }
}
"@

function Get-Commit { $o = Get-CimInstance Win32_OperatingSystem
  [pscustomobject]@{ Used = [math]::Round(($o.TotalVirtualMemorySize - $o.FreeVirtualMemory)/1MB,1)
                     Total = [math]::Round($o.TotalVirtualMemorySize/1MB,1)
                     RamFree = [math]::Round($o.FreePhysicalMemory/1MB,1) } }

$now = Get-Date
$before = Get-Commit
$visible = [WinEnum]::VisiblePids()
$cand = Get-CimInstance Win32_Process -Filter "name='explorer.exe'" | Where-Object {
  $_.CommandLine -match '/factory,\{75dff2b7' -and
  ($now - $_.CreationDate).TotalHours -gt $MinAgeHours -and
  -not $visible.Contains([uint32]$_.ProcessId)
}
# 规则 2：Monitor 残留管道——tail -f / grep --line-buffered 活过 24h（12-18 一次 8 个，最老 10 天）
$cand2 = Get-CimInstance Win32_Process -Filter "name='tail.exe' or name='grep.exe'" | Where-Object {
  ($_.CommandLine -match '\s-f\s' -or $_.CommandLine -match '--line-buffered') -and
  ($now - $_.CreationDate).TotalHours -gt 24
}
$nExp = @($cand).Count; $nMon = @($cand2).Count
$cand = @($cand) + @($cand2)
$freedMB = [math]::Round((($cand | Measure-Object PrivatePageCount -Sum).Sum)/1MB)
if (-not $DryRun) { foreach ($p in $cand) { Stop-Process -Id $p.ProcessId -Force } ; if ($cand) { Start-Sleep 2 } }
$after = Get-Commit

# 只报告的项
$warn = @()
$wt = Get-Process WindowsTerminal | Measure-Object PrivateMemorySize64 -Sum
if ($wt.Sum -gt 6GB) { $warn += "WindowsTerminal 私有内存 {0:N1}G（建议空闲时关掉重开）" -f ($wt.Sum/1GB) }
if ($after.Used / $after.Total -gt 0.85) { $warn += "内存提交 {0}G/{1}G 超 85%，pagefile 会继续扩" -f $after.Used, $after.Total }
$pf = Get-CimInstance Win32_PageFileUsage | Select-Object -First 1
$eFree = [math]::Round((Get-PSDrive E).Free/1GB,1)
if ($eFree -lt 3) { $warn += "E 盘只剩 ${eFree}G（pagefile 在 E）" }

$tag = if ($DryRun) { '（演练，未执行）' } else { '' }
# 只报告：开了 >72h 的本地预览服务（可能还有 demo 在用，不自动杀）
$srv = Get-CimInstance Win32_Process -Filter "name='python.exe'" | Where-Object {
  $_.CommandLine -match 'http\.server|rangesrv' -and ($now - $_.CreationDate).TotalHours -gt 72 }
if ($srv) { $warn += "本地预览服务开了 >3 天：" + (($srv | ForEach-Object { ($_.CommandLine -replace '.*?(http\.server|rangesrv\.py\S*)\s*','$1 ').Trim() }) -join '；') }

$line = "{0:yyyy-MM-dd HH:mm} 结束 explorer 残留 {1} 个 + 监控残留 {2} 个 ≈{3}M{4}｜提交 {5}→{6}G / {7}G｜pagefile {8}M｜E 剩 {9}G" -f `
  $now, $nExp, $nMon, $freedMB, $tag, $before.Used, $after.Used, $after.Total, $pf.AllocatedBaseSize, $eFree
Write-Output $line; $warn | ForEach-Object { Write-Output "  ⚠ $_" }

# 有动作或有告警才落日志，免得刷屏
if (@($cand).Count -gt 0 -or $warn.Count -gt 0) {
  $dir = 'C:\ADHD_agent\KB\_自动流水\内存清理'
  New-Item -ItemType Directory -Force $dir | Out-Null
  $f = Join-Path $dir ("内存清理_{0:yyyyMM}.md" -f $now)
  $body = @("- $line") + ($warn | ForEach-Object { "  - ⚠ $_" })
  Add-Content -Path $f -Value $body -Encoding UTF8
}
