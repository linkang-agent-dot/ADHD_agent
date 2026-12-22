param(
    [int]$TimeoutSeconds = 8
)

$ErrorActionPreference = 'Continue'

function Test-HttpsHandshake {
    param([string]$Url)
    $output = & curl.exe -sS -I --http1.1 --max-time $TimeoutSeconds $Url 2>&1
    $code = $LASTEXITCODE
    [pscustomobject]@{
        url = $Url
        ok = ($code -eq 0)
        curl_exit = $code
        detail = (($output | Select-Object -First 2) -join ' ')
    }
}

$main = Test-HttpsHandshake 'https://www.douyin.com/'
$cdnHosts = @(
    'https://v11-weba.douyinvod.com/',
    'https://v26-web.douyinvod.com/'
)
$cdn = @(foreach ($url in $cdnHosts) { Test-HttpsHandshake $url })
$cdnOk = @($cdn | Where-Object { $_.ok }).Count -gt 0

$status = if (-not $main.ok) {
    'MAIN_SITE_UNREACHABLE'
} elseif (-not $cdnOk) {
    'CDN_TLS_RESET'
} else {
    'READY'
}

$result = [pscustomobject]@{
    checked_at = (Get-Date).ToString('o')
    status = $status
    main_site = $main
    media_cdns = $cdn
    recommended_route = if ($status -eq 'READY') {
        'controlled_browser'
    } elseif ($status -eq 'CDN_TLS_RESET') {
        'remote_chrome_worker'
    } else {
        'stop_and_check_network'
    }
}

$result | ConvertTo-Json -Depth 5

if ($status -eq 'READY') { exit 0 }
if ($status -eq 'CDN_TLS_RESET') { exit 3 }
exit 2
