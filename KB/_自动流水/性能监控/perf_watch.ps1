param([int]$Minutes = 30, [int]$IntervalSec = 60, [string]$Out = "C:\ADHD_agent\KB\_自动流水\性能监控\perf_$(Get-Date -Format yyyyMMdd_HHmm).csv")
# 每 IntervalSec 秒采一次整机内存/CPU/显卡/GameViewer/MsMpEng，写 CSV。只读，不改任何设置。
$end = (Get-Date).AddMinutes($Minutes)
"time,mem_used_gb,mem_pct,cpu_pct,gpu_util,gpu_mem_mib,gpu_temp,msmpeng_cpu_s,gameviewer_svc,gameviewer_procs,bf_last_run" | Set-Content $Out -Encoding utf8
while ((Get-Date) -lt $end) {
  $os = Get-CimInstance Win32_OperatingSystem
  $tot = $os.TotalVisibleMemorySize / 1MB; $free = $os.FreePhysicalMemory / 1MB
  $used = [math]::Round($tot - $free, 2); $pct = [math]::Round(100 * ($tot - $free) / $tot, 1)
  $cpu = [math]::Round((Get-CimInstance Win32_Processor | Measure-Object LoadPercentage -Average).Average, 0)
  $g = (nvidia-smi --query-gpu=utilization.gpu,memory.used,temperature.gpu --format=csv,noheader,nounits) -split ',\s*'
  $mp = (Get-Process MsMpEng -ErrorAction SilentlyContinue).CPU; $mp = if ($mp) { [math]::Round($mp, 0) } else { "" }
  $svc = (Get-Service GameViewerService -ErrorAction SilentlyContinue).Status
  $gvp = @(Get-Process GameViewer* -ErrorAction SilentlyContinue).Count
  $bf = (Get-ScheduledTask -TaskName ClaudeX3BlackFridayMonitor -ErrorAction SilentlyContinue | Get-ScheduledTaskInfo).LastRunTime
  "$(Get-Date -Format HH:mm:ss),$used,$pct,$cpu,$($g[0]),$($g[1]),$($g[2]),$mp,$svc,$gvp,$bf" | Add-Content $Out -Encoding utf8
  Start-Sleep -Seconds $IntervalSec
}
"DONE $Out"
