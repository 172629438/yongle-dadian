#Requires -Version 5.1
<#
  TEMP 垃圾哨兵 v1.0
  用途：扫描 %TEMP% 中的浏览器自动化残留、超期文件、安装包缓存，输出报告并按需清理。
  作者：金轮 · 2026-10-22 · 由 179GB 事故沉淀

  用法：
    powershell -NoProfile -ExecutionPolicy Bypass -File temp-guard.ps1            # 只报告
    powershell -NoProfile -ExecutionPolicy Bypass -File temp-guard.ps1 -Clean -Days 7
    powershell -NoProfile -ExecutionPolicy Bypass -File temp-guard.ps1 -CleanProfilesOnly

  参数：
    -Clean               执行清理（默认只报告）
    -Days N              清理 N 天以前的文件，默认 7
    -CleanProfilesOnly   只清浏览器自动化 profile，不动其他
    -Report <路径>       报告输出路径
#>
param(
    [switch]$Clean,
    [int]$Days = 7,
    [switch]$CleanProfilesOnly,
    [string]$Report = ""
)
$ErrorActionPreference = 'SilentlyContinue'
$temp = $env:TEMP
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
if (-not $Report) { $Report = Join-Path $env:USERPROFILE "temp-guard-$stamp.txt" }

$lines = New-Object System.Collections.ArrayList
function W($s) { [void]$lines.Add([string]$s); Write-Host $s }

W "==================================================="
W " TEMP 垃圾哨兵  $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
W " 目标: $temp"
W " 模式: $(if($Clean){'清理'}else{'只报告'})  阈值: $Days 天"
W "==================================================="
W ""

# ── 总量 ──
$rc = robocopy $temp NULL /L /S /NJH /BYTES /NFL /NDL /NC /NS /NP /R:0 /W:0 2>$null
$totalLine = $rc | Select-String -Pattern '^\s+Bytes :'
$filesLine = $rc | Select-String -Pattern '^\s+Files :'
if ($totalLine) {
    $bytes = [int64](($totalLine.ToString() -split '\s+') | Where-Object { $_ -match '^\d+$' } | Select-Object -First 1)
    W ("总占用: " + [math]::Round($bytes/1GB, 2) + " GB")
}
if ($filesLine) {
    $fc = (($filesLine.ToString() -split '\s+') | Where-Object { $_ -match '^\d+$' } | Select-Object -First 1)
    W ("总文件数: $fc")
}
W ""

# ── 分类统计 ──
$buckets = @{
    'Playwright/浏览器自动化 profile' = @{ pattern = 'playwright_chromiumdev_profile|cdp-|lx-|plab-cdp|plabverify|vrchk|vraudit|lxreview|_cdpSiteFix|vrmu|v10prof|r15f|vrfinal'; items = @() }
    '钉钉升级包残留'                  = @{ pattern = '^DingTalkUpdate_'; items = @() }
    '安装包/下载残留'                 = @{ pattern = 'Install|setup|\.exe$|\.zip$|\.msi$'; items = @() }
    'PyInstaller 解包残留'            = @{ pattern = '^_MEI'; items = @() }
    '日志文件'                        = @{ pattern = '\.log$'; items = @() }
}

$totalReclaim = 0
$toDelete = New-Object System.Collections.ArrayList

foreach ($e in (Get-ChildItem -LiteralPath $temp -Force)) {
    foreach ($k in $buckets.Keys) {
        if ($e.Name -match $buckets[$k].pattern) {
            $sz = 0
            if ($e.PSIsContainer) {
                $sz = (Get-ChildItem -LiteralPath $e.FullName -Recurse -File -Force | Measure-Object Length -Sum).Sum
            } else {
                $sz = $e.Length
            }
            if (-not $sz) { $sz = 0 }
            $buckets[$k].items += [PSCustomObject]@{ Name = $e.Name; GB = [math]::Round($sz/1GB, 3); Path = $e.FullName }
            break
        }
    }
}

W "── 分类盘点 ──"
foreach ($k in $buckets.Keys) {
    $items = $buckets[$k].items
    if ($items.Count -eq 0) { continue }
    $sum = ($items | Measure-Object GB -Sum).Sum
    $totalReclaim += $sum
    W ("  [$k] " + $items.Count + " 项, " + [math]::Round($sum,2) + " GB")
    $items | Sort-Object GB -Descending | Select-Object -First 3 | ForEach-Object {
        W ("      · " + $_.Name + "  " + $_.GB + " GB")
    }
}
W ("  ── 可回收合计: " + [math]::Round($totalReclaim,2) + " GB")
W ""

# ── 清理 ──
if ($Clean) {
    W "── 执行清理 ──"
    $cutoff = (Get-Date).AddDays(-$Days)
    $freed = 0; $ok = 0; $fail = 0

    if ($buckets.ContainsKey('Playwright/浏览器自动化 profile')) {
        foreach ($it in $buckets['Playwright/浏览器自动化 profile'].items) {
            try {
                Remove-Item -LiteralPath $it.Path -Recurse -Force -ErrorAction Stop
                $freed += $it.GB; $ok++
            } catch { $fail++ }
        }
    }

    if (-not $CleanProfilesOnly) {
        foreach ($k in @('钉钉升级包残留','安装包/下载残留','PyInstaller 解包残留','日志文件')) {
            if (-not $buckets.ContainsKey($k)) { continue }
            foreach ($it in $buckets[$k].items) {
                try {
                    $item = Get-Item -LiteralPath $it.Path -Force
                    if ($item.LastWriteTime -lt $cutoff) {
                        Remove-Item -LiteralPath $it.Path -Recurse -Force -ErrorAction Stop
                        $freed += $it.GB; $ok++
                    }
                } catch { $fail++ }
            }
        }
        # 超期普通文件
        Get-ChildItem -LiteralPath $temp -Force -File |
            Where-Object { $_.LastWriteTime -lt $cutoff } |
            ForEach-Object {
                try { $freed += $_.Length/1GB; Remove-Item -LiteralPath $_.FullName -Force -ErrorAction Stop; $ok++ } catch { $fail++ }
            }
    }

    W ("  已删除: $ok 项, 失败: $fail 项")
    W ("  释放: " + [math]::Round($freed,2) + " GB")
    $after = Get-PSDrive C
    W ("  C 盘可用: " + [math]::Round($after.Free/1GB,2) + " GB")
}
else {
    W "提示: 加 -Clean 执行清理；加 -CleanProfilesOnly 只清浏览器残留。"
}

W ""
W "报告已存: $Report"
$lines | Out-File -FilePath $Report -Encoding UTF8
