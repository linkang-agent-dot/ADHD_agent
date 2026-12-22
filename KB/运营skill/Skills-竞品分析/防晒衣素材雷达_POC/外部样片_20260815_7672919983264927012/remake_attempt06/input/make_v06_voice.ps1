$ErrorActionPreference = 'Stop'

$taskRoot = Split-Path -Parent $PSScriptRoot
$outPath = Join-Path $taskRoot 'input\v06_voice_huihui.wav'

$voice = New-Object -ComObject SAPI.SpVoice
$tokens = $voice.GetVoices()
$huihui = $null
for ($index = 0; $index -lt $tokens.Count; $index++) {
    $candidate = $tokens.Item($index)
    if ($candidate.GetDescription() -like 'Microsoft Huihui Desktop*') {
        $huihui = $candidate
        break
    }
}
if ($null -eq $huihui) {
    throw 'Microsoft Huihui Desktop SAPI voice is unavailable.'
}
$voice.Voice = $huihui
$voice.Rate = 2
$voice.Volume = 100
$stream = New-Object -ComObject SAPI.SpFileStream
$stream.Open($outPath, 3, $false)
$voice.AudioOutputStream = $stream
$copy = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('5Yab6K6t5pyA6Zq+5Y+X55qE77yM5LiN5Y+q5piv54Ot44CC5rGX5LiA5Ye677yM5pmu6YCa5b2p6Imy5YaF5pCt5Y+I6buP5Y+I6Ze377yM6IKp5bim5ZKM6L656L656L+Y5YWo6YCP5Ye65p2l44CC5o2i5oiQ57KJ5bqV6IKk77yM5YWI5oqK6Imy5beu5Y6L5LiL5Y6744CC57uG6IKp5bim77yM5LiA54mH5byP5bmz5pW06L6557yY77yM55m9VOS4iuWwseWwkeWHoOmBk+aKoumVnOeahOeXleOAguWGsOS4nemdouaWme+8jOa4heeIvemAj+awlO+8jOWHuuaxl+S7peWQjuS5n+S4jeWuueaYk+m7j+i6q+OAguaNouS4iuS7peWQju+8jOato+mdouS4jemAj+iJsu+8jOiDjOmdouS5n+WwkeS6huWLkueXleWHuOi1t+OAguWGm+iureermeS4gOWkqe+8jOS5n+S4jeeUqOm7j+WRvOWRvOWcsOi6sumVnOWktOOAguaXoOeXleOAgemAj+awlOOAgea4heeIve+8jOWGm+iureeZvVTlhoXmkK3vvIzpgInlroPlsLHnnIHlv4PjgII='))

try {
    [void]$voice.Speak($copy.Trim())
}
finally {
    $stream.Close()
}

Write-Output $outPath
