$want = 'CenterServer','GameServer','MapServer','Unity'
$p = Get-Process -Name $want -ErrorAction SilentlyContinue
$miss = $want | Where-Object { $_ -notin $p.ProcessName }
$c = [math]::Round((Get-PSDrive C).Free/1GB,2)
$flag = if ($miss -or $c -lt 1.5) { 'ALERT' } else { 'OK' }
$line = "{0:MM-dd HH:mm} {3} 缺进程=[{1}] C盘={2}GB" -f (Get-Date), ($miss -join ','), $c, $flag
Add-Content -Path (Join-Path $PSScriptRoot ('env_watch_log_{0:yyyyMMdd}.txt' -f (Get-Date))) -Value $line -Encoding utf8