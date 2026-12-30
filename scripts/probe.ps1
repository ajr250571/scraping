$ProgressPreference = 'SilentlyContinue'
$ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
foreach ($u in @("https://hipercolchonerias.com.ar/products.json?page=1&limit=2", "https://hipercolchonerias.com.ar/")) {
  Write-Host "=== $u"
  curl.exe -s -o "$env:TEMP\out.bin" -D "$env:TEMP\out.hdr" -w "code:%{http_code} size:%{size_download} time:%{time_total} ip:%{remote_ip}`n" -A $ua --compressed --max-time 60 $u
  if (Test-Path "$env:TEMP\out.bin") {
    $bytes = [System.IO.File]::ReadAllBytes("$env:TEMP\out.bin")
    Write-Host ("bytes: " + $bytes.Length)
    Write-Host ([System.Text.Encoding]::UTF8.GetString($bytes, 0, [Math]::Min(400, $bytes.Length)))
  }
}
