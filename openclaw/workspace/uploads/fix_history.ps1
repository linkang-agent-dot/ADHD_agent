$f = 'C:\ADHD_agent\openclaw\workspace\flight_data\flight_history.json'
if ((Get-Item $f).Length -eq 0) {
    Write-Output 'FILE IS EMPTY'
    Set-Content -Path $f -Value '{}' -Encoding UTF8
    Write-Output 'Fixed'
} else {
    Write-Output ('Size: ' + (Get-Item $f).Length)
    Get-Content $f -Raw
}
