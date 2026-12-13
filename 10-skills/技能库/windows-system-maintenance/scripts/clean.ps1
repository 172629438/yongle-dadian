param(
    [switch]$Apply,
    [int]$Days = 7,
    [switch]$ProfilesOnly,
    [string]$Target = "$env:TEMP"
)
$ErrorActionPreference = 'SilentlyContinue'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$root = Join-Path $env:TEMP 'syscheck'
New-Item -ItemType Directory -Path $root -Force | Out-Null
$log = Join-Path $root "clean-$stamp.log"
function L($s) { $s | Tee-Object -FilePath $log -Append }

L ("=== 清理 " + $(if ($Apply) { "APPLY" } else { "DRYRUN" }) + "  阈值=" + $Days + " 天  目标=" + $Target + " ===")

# 浏览器自动化残留（零风险，无条件可删）
$profilePattern = 'playwright_chromiumdev_profile|cdp[-_]|HeadlessChrome|^vs-|v10prof|r15f|^rg-|vrfinal|_cdp|^lx-|plab-cdp|plabverify|vrchk|vraudit|lxreview|^l2p$|vrmu'

function Is-ChromeProfile($p) {
    try {
        $names = (Get-ChildItem -LiteralPath $p -Force -ErrorAction Stop | Select-Object -First 20 -ExpandProperty Name)
    } catch { return $false }
    return ($names -contains 'Default') -or ($names -contains 'Local State') -or ($names -contains 'GPUPersistentCache') -or ($names -contains 'GrShaderCache')
}

$profiles = @()
foreach ($e in (Get-ChildItem -LiteralPath $Target -Force -Directory)) {
    if ($e.Name -match $profilePattern) {
        if (Is-ChromeProfile $e.FullName) { $profiles += $e }
    }
}
$profSize = 0
foreach ($p in $profiles) {
    $profSize += (Get-ChildItem -LiteralPath $p.FullName -Recurse -File -Force | Measure-Object Length -Sum).Sum
}
L ("  浏览器自动化残留: " + $profiles.Count + " 个目录, " + [math]::Round($profSize/1GB,2) + " GB")

# 其他分类
$cats = @{
    '钉钉升级包' = '^DingTalkUpdate_'
    '安装包残留' = 'Install|Setup|\.exe$|\.msi$|\.zip$'
    'PyInstaller' = '^_MEI'
    '日志文件' = '\.log$'
}
$others = @{}
foreach ($k in $cats.Keys) {
    $items = @(Get-ChildItem -LiteralPath $Target -Force | Where-Object { $_.Name -match $cats[$k] })
    $sz = 0
    foreach ($i in $items) {
        if ($i.PSIsContainer) { $sz += (Get-ChildItem -LiteralPath $i.FullName -Recurse -File -Force | Measure-Object Length -Sum).Sum }
        else { $sz += $i.Length }
    }
    $others[$k] = @{ Items = $items; Size = $sz }
    if ($items.Count -gt 0) { L ("  " + $k + ": " + $items.Count + " 项, " + [math]::Round($sz/1GB,2) + " GB") }
}

if (-not $Apply) {
    L ""
    L "  DRYRUN 结束，未删除任何文件。加 -Apply 执行。"
    L ("  日志: " + $log)
    return
}

# 执行
$freed = 0; $ok = 0; $fail = 0
L ""
L "=== 开始清理 ==="
foreach ($p in $profiles) {
    $s = (Get-ChildItem -LiteralPath $p.FullName -Recurse -File -Force | Measure-Object Length -Sum).Sum
    try {
        Remove-Item -LiteralPath $p.FullName -Recurse -Force -ErrorAction Stop
        $freed += $s; $ok++
    } catch { $fail++ }
}
if (-not $ProfilesOnly) {
    $cutoff = (Get-Date).AddDays(-$Days)
    foreach ($k in $others.Keys) {
        foreach ($i in $others[$k].Items) {
            if ($i.LastWriteTime -lt $cutoff) {
                $s = if ($i.PSIsContainer) { (Get-ChildItem -LiteralPath $i.FullName -Recurse -File -Force | Measure-Object Length -Sum).Sum } else { $i.Length }
                try { Remove-Item -LiteralPath $i.FullName -Recurse -Force -ErrorAction Stop; $freed += $s; $ok++ } catch { $fail++ }
            }
        }
    }
    # 超期普通文件
    Get-ChildItem -LiteralPath $Target -Force -File | Where-Object { $_.LastWriteTime -lt $cutoff } | ForEach-Object {
        try { $freed += $_.Length; Remove-Item -LiteralPath $_.FullName -Force -ErrorAction Stop; $ok++ } catch { $fail++ }
    }
}
$c = Get-PSDrive C
L ("  删除成功 " + $ok + " 项, 失败 " + $fail + " 项")
L ("  释放 " + [math]::Round($freed/1GB,2) + " GB")
L ("  C 盘可用 " + [math]::Round($c.Free/1GB,2) + " GB")
L ("  日志: " + $log)
