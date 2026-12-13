$ErrorActionPreference = 'Continue'
$dir  = 'C:\Users\LENOVO\.hanako\_tmp\data\syscheck-20261112'
$out  = Join-Path $dir 'sfc-result.txt'
$done = Join-Path $dir 'sfc-result.done'
$trace = Join-Path $dir 'sfc-trace.txt'

Remove-Item -LiteralPath $out, $done, $trace -Force -ErrorAction SilentlyContinue

try {
    "step1 start $(Get-Date -Format HH:mm:ss)" | Out-File -LiteralPath $trace -Encoding UTF8

    # sfc 向控制台写 UTF-16，管道读取必须匹配控制台输出编码
    [Console]::OutputEncoding = [System.Text.Encoding]::Unicode

    "step2 encoding set" | Out-File -LiteralPath $trace -Append -Encoding UTF8

    $o = & "$env:SystemRoot\System32\sfc.exe" /verifyonly 2>&1
    "step3 sfc returned, exit=$LASTEXITCODE, lines=$($o.Count)" | Out-File -LiteralPath $trace -Append -Encoding UTF8

    $text = ($o | ForEach-Object { $_.ToString() }) -join "`r`n"
    $text | Out-File -LiteralPath $out -Encoding UTF8

    "step4 written" | Out-File -LiteralPath $trace -Append -Encoding UTF8
} catch {
    "ERROR: $($_.Exception.Message)" | Out-File -LiteralPath $trace -Append -Encoding UTF8
}

"DONE" | Out-File -LiteralPath $done -Encoding UTF8
