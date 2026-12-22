$want = 'CenterServer','GameServer','MapServer','Unity'
$p = Get-Process -Name $want -ErrorAction SilentlyContinue
$miss = $want | Where-Object { $_ -notin $p.ProcessName }
$c = [math]::Round((Get-PSDrive C).Free/1GB,2)
"{0:MM-dd HH:mm} 缺进程=[{1}] C盘={2}GB" -f (Get-Date), ($miss -join ','), $c
