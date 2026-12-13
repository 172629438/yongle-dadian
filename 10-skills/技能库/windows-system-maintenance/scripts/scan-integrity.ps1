$ErrorActionPreference = 'Continue'
$dir  = 'C:\Users\LENOVO\.hanako\_tmp\data\syscheck-20261112'
$log  = Join-Path $dir 'repair-scan.txt'
$done = Join-Path $dir 'repair-scan.done'

Remove-Item -LiteralPath $done -Force -ErrorAction SilentlyContinue

"=== DISM /Online /Cleanup-Image /ScanHealth ===" | Out-File -LiteralPath $log -Encoding UTF8
$d = & dism /online /cleanup-image /scanhealth 2>&1
$d | Out-File -LiteralPath $log -Append -Encoding UTF8

"" | Out-File -LiteralPath $log -Append -Encoding UTF8
"=== SFC /verifyonly ===" | Out-File -LiteralPath $log -Append -Encoding UTF8
$s = & sfc /verifyonly 2>&1
$s | Out-File -LiteralPath $log -Append -Encoding UTF8

"DONE" | Out-File -LiteralPath $done -Encoding UTF8
