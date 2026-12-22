$i = 0
while ($i -lt 30) {
    try {
        $r = Invoke-WebRequest -Uri 'http://localhost:2375/version' -TimeoutSec 2 -ErrorAction Stop
        Write-Host 'Docker ready'
        break
    } catch {
        Start-Sleep -Seconds 2
        $i += 2
    }
}
if ($i -ge 30) { Write-Host 'Docker timeout' }
