$ErrorActionPreference = 'Stop'
$ts = [int][double]::Parse((Get-Date -UFormat %s))
$out = 'D:\Zhenggonglu-APK-Patch\work\ota-raw.bin'
if (Test-Path $out) { Remove-Item $out -Force }
$headers = @{
    'Tokenparam'  = "CosAppMakeBigMoney,$ts"
    'userParams'  = ''
    'X-Device-Id' = '11111111-2222-4333-8444-555555555555'
    'User-Agent'  = 'cosav/3.0.45 (Android)'
}
try {
    $resp = Invoke-WebRequest -Uri 'https://api.cosa-ddc.com/api/app/v1/ota/get_hot_update_enc' -Headers $headers -TimeoutSec 120 -UseBasicParsing
    [System.IO.File]::WriteAllBytes($out, $resp.RawContentStream.ToArray())
    "status=$($resp.StatusCode) type=$($resp.Headers['Content-Type']) len=$((Get-Item $out).Length)"
    $b = [System.IO.File]::ReadAllBytes($out)
    "magic=" + ([System.BitConverter]::ToString($b[0..7]))
    "head=" + [System.Text.Encoding]::ASCII.GetString($b[0..160])
} catch {
    "ERR " + $_.Exception.Message
}
