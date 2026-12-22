# 每日节日日报自动打开器
# 用法: open_festival_report.ps1            → 默认扫全部前缀 X3/X2/P2
#       open_festival_report.ps1 -Prefix X3 → 只扫某一前缀
# 扫 KB 节日日报_实时目录下 "{Prefix}*日报_latest.html"，把"今天更新过的"每一份都打开
# （2026-07-06 修复①：原逻辑只开"最新一份"，多节日并行时永远只弹最后刷新的那个 → 改为逐份打开。
#   修复②：Prefix 改可选+默认全前缀循环——schtasks /tr 有 261 字符上限，塞不下多次调用。）
# （节日没在跑 / 文件是旧的就跳过，避免弹无意义的旧报告）
param(
    [string[]]$Prefix = @('X3', 'X2', 'P2')
)

$dir     = $env:USERPROFILE
$scanDir = "C:\ADHD_agent\KB\产出-数据分析\节日日报_实时"  # 2026-06-22 监控产出已从 home 迁到此 KB 落地区
$logFile = Join-Path $dir "_festival_open_log.txt"
$stamp   = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

foreach ($p in $Prefix) {
    try {
        $todays = Get-ChildItem -Path $scanDir -Filter "$p*日报_latest.html" -ErrorAction SilentlyContinue |
                  Where-Object { $_.LastWriteTime.Date -eq (Get-Date).Date }

        if (-not $todays) {
            Add-Content -Path $logFile -Value "[$stamp] $p 无今天更新的 latest 日报，跳过" -Encoding UTF8
            continue
        }

        foreach ($f in $todays) {
            Start-Process $f.FullName
            Add-Content -Path $logFile -Value "[$stamp] $p 已打开 $($f.Name)" -Encoding UTF8
            Start-Sleep -Milliseconds 800   # 错开弹窗，避免浏览器抢占
        }
    } catch {
        Add-Content -Path $logFile -Value "[$stamp] $p 异常: $_" -Encoding UTF8
    }
}
