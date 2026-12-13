<#
  系统完整性检查与修复 · 只读优先，修复需显式开关
  用法：
    powershell -NoProfile -ExecutionPolicy Bypass -File repair-system.ps1 -Scan
    powershell -NoProfile -ExecutionPolicy Bypass -File repair-system.ps1 -Repair
#>
param([switch]$Scan, [switch]$Repair)
if (-not $Scan -and -not $Repair) { $Scan = $true }

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$root = Join-Path $env:TEMP "syscheck"; New-Item -ItemType Directory -Path $root -Force | Out-Null
$outDir = Join-Path $root "repair-$stamp"
New-Item -ItemType Directory -Path $outDir -Force | Out-Null
$log = Join-Path $outDir "repair.log"
function L($s) { $s | Tee-Object -FilePath $log -Append }

L "=============================================="
L " 系统完整性与修复  $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
L " 模式: $(if($Repair){'REPAIR'}else{'SCAN'})"
L "=============================================="

# ── 1. 组件存储健康 ──
L ""
L "[1/5] DISM ScanHealth（组件存储）…"
$dism = & dism /Online /Cleanup-Image /ScanHealth 2>&1 | Out-String
$log | Out-Null
$dism | Tee-Object -FilePath $log -Append
$corrupt = $dism -match '发现组件存储损坏|The component store is repairable|component store corruption'
$healthy = $dism -match '未检测到组件存储损坏|No component store corruption detected'
L ("  判定: " + $(if($corrupt){'存在损坏，可修复'}elseif($healthy){'健康'}else{'结果不明，见上方原文'}))

# ── 2. 系统文件校验 ──
L ""
L "[2/5] SFC 系统文件校验（约 5-20 分钟）…"
if ($Repair) {
    $sfc = & sfc /scannow 2>&1 | Out-String
} else {
    $sfc = & sfc /verifyonly 2>&1 | Out-String
}
$sfc | Tee-Object -FilePath $log -Append
$sfcBad = $sfc -match '找到了损坏文件|found corrupt files'
$sfcFixed = $sfc -match '成功修复|successfully repaired'
L ("  判定: " + $(if($sfcBad -and $sfcFixed){'发现并已修复'}elseif($sfcBad){'发现损坏但未能全部修复'}else{'未发现完整性冲突'}))

# ── 3. 组件存储清理（WinSxS） ──
if ($Repair) {
    L ""
    L "[3/5] DISM StartComponentCleanup（清理 WinSxS 旧组件，10-30 分钟）…"
    $cl = & dism /Online /Cleanup-Image /StartComponentCleanup 2>&1 | Out-String
    $cl | Tee-Object -FilePath $log -Append
} else {
    L ""
    L "[3/5] 组件存储分析（只读）…"
    $an = & dism /Online /Cleanup-Image /AnalyzeComponentStore 2>&1 | Out-String
    $an | Tee-Object -FilePath $log -Append
}

# ── 4. 磁盘表面扫描（在线，不锁盘） ──
L ""
L "[4/5] 磁盘在线扫描 C:（只读，不锁盘）…"
$chk = & chkdsk C: /scan 2>&1 | Out-String
$chk | Tee-Object -FilePath $log -Append
L ("  判定: " + $(if($chk -match '未发现任何问题|No problems were found'){'文件系统无异常'}else{'见上方原文'}))

# ── 5. 卷健康 ──
L ""
L "[5/5] 卷与磁盘健康状态…"
Get-Volume | Where-Object DriveLetter | ForEach-Object {
    L ("  " + $_.DriveLetter + ": Health=" + $_.HealthStatus + " Op=" + $_.OperationalStatus)
}
Get-PhysicalDisk | ForEach-Object {
    L ("  " + $_.FriendlyName + " Health=" + $_.HealthStatus + " Wear=" + $_.Wear)
}

L ""
L "=============================================="
L " 完成。完整日志: $log"
L "=============================================="
