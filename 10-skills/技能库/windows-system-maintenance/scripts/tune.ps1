<#
  工作站启动优化 · 可回滚版
  执行前自动备份全部改动，生成 rollback.ps1
  用法：
    powershell -NoProfile -ExecutionPolicy Bypass -File optimize.ps1 -DryRun
    powershell -NoProfile -ExecutionPolicy Bypass -File optimize.ps1 -Apply
#>
param(
    [switch]$Apply,
    [switch]$DryRun,
    [switch]$IncludeRazer,   # 同时处理雷蛇 4 个服务（默认不动）
    [switch]$Include123      # 同时处理 123 云盘 2 个服务（默认不动）
)
$ErrorActionPreference = 'Continue'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backupDir = "C:\Users\LENOVO\.hanako\_tmp\data\optimize-$stamp"
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
$backup = [ordered]@{
    timestamp   = (Get-Date).ToString('s')
    prefetch    = @{}
    runKeys     = @()
    services    = @()
    pnpDevices  = @()
}
$log = New-Object System.Collections.ArrayList
function L($s) { [void]$log.Add($s); Write-Host $s }
$mode = if ($Apply) { "APPLY" } else { "DRYRUN" }
L "=== MODE: $mode ==="

# ───────────────────────────── 1. Prefetch 恢复 ─────────────────────────────
$pfKey = 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management\PrefetchParameters'
$cur = (Get-ItemProperty -Path $pfKey -Name EnablePrefetcher -ErrorAction SilentlyContinue).EnablePrefetcher
$backup.prefetch.EnablePrefetcher_before = $cur
L "[1] EnablePrefetcher 当前 = $cur (应为 3)"
if ($Apply -and $cur -ne 3) {
    Set-ItemProperty -Path $pfKey -Name EnablePrefetcher -Value 3 -Type DWord
    $after = (Get-ItemProperty -Path $pfKey -Name EnablePrefetcher).EnablePrefetcher
    L "    -> 已改为 $after"
} elseif ($cur -eq 3) { L "    -> 已是 3，跳过" }

# ───────────────────── 2. 关闭非必需开机启动项 ─────────────────────
# 只动 HKCU 与 HKLM Run（不含 RunOnce），改名而非删除，便于回滚
$toDisable = @(
    'ACUW18ZA','ACDSeeCommanderUltimate18',
    'Steam','RazerAppEngine','cloudmusic',
    'MuMuNxMain','MuMuPlayerService',
    'Thunder','Xmp',
    'BaiduYunGuanjia','BaiduYunDetect',
    'quark','com.alicloud.smartdrive','eCloud',
    'GameViewer','IDMan',
    'MicrosoftEdgeAutoLaunch_855B8B08037EA344FA06C7FE8A211328',
    'Mathworks Service Host',
    'Autodesk Access Service','Autodesk Access'
)
$runPaths = @(
    'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run',
    'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run',
    'HKLM:\SOFTWARE\Wow6432Node\Microsoft\Windows\CurrentVersion\Run'
)
$disabled = 0
foreach ($rp in $runPaths) {
    if (-not (Test-Path $rp)) { continue }
    $props = (Get-ItemProperty -Path $rp).PSObject.Properties | Where-Object { $_.Name -notlike 'PS*' }
    foreach ($p in $props) {
        if ($toDisable -contains $p.Name) {
            $backup.runKeys += [PSCustomObject]@{ Path = $rp; Name = $p.Name; Value = $p.Value }
            if ($Apply) {
                $newName = "_disabled_" + $p.Name
                New-ItemProperty -Path $rp -Name $newName -Value $p.Value -PropertyType String -Force | Out-Null
                Remove-ItemProperty -Path $rp -Name $p.Name -Force
                L "    -> 已停用: $($p.Name)  (原值备份: $newName)"
            } else {
                L "    [待停用] $($p.Name) = $($p.Value)"
            }
            $disabled++
        }
    }
}
L "[2] 启动项处理: $disabled 项"

# ───────────────────── 3. 非必需服务改为手动 ─────────────────────
$svcToManual = @(
    'Flash Helper Service','FlashCenterSvc',
    'PDAgent','PDEngine',
    'Autodesk Access Service Host','Autodesk CER Service',
    'DSAService','DSAUpdateService','SystemUsageReportSvc_QUEENCREEK',
    'GoogleUpdaterInternalService157.0.8089.0','GoogleUpdaterService157.0.8089.0',
    'QuarkUpdaterInternalService1.0.0.21','QuarkUpdaterService1.0.0.21'
)
$svcCount = 0
foreach ($sn in $svcToManual) {
    $svc = Get-CimInstance Win32_Service -Filter "Name='$sn'" -ErrorAction SilentlyContinue
    if (-not $svc) { continue }
    $backup.services += [PSCustomObject]@{ Name = $sn; StartMode_before = $svc.StartMode; State_before = $svc.State }
    if ($Apply) {
        Set-Service -Name $sn -StartupType Manual -ErrorAction SilentlyContinue
        if ($svc.State -eq 'Running') { Stop-Service -Name $sn -Force -ErrorAction SilentlyContinue }
        L "    -> $sn : $($svc.StartMode) -> Manual"
    } else {
        L "    [待改] $sn : $($svc.StartMode) -> Manual"
    }
    $svcCount++
}
L "[3] 服务处理: $svcCount 项"

# ── SVC-OPTIONAL: 仅在显式开关下处理 ──
$optional = @()
if ($IncludeRazer) {
    $optional += @('Razer Chroma SDK Server','Razer Chroma SDK Service','Razer Chroma Stream Server','Razer Game Manager Service 3')
}
if ($Include123) {
    $optional += @('123SyncCloud Maintenance Service','123SyncCloud Upgrade Service')
}
$optCount = 0
foreach ($sn in $optional) {
    $svc = Get-CimInstance Win32_Service -Filter "Name='$sn'" -ErrorAction SilentlyContinue
    if (-not $svc) { continue }
    $backup.services += [PSCustomObject]@{ Name = $sn; StartMode_before = $svc.StartMode; State_before = $svc.State }
    if ($Apply) {
        Set-Service -Name $sn -StartupType Manual -ErrorAction SilentlyContinue
        if ($svc.State -eq 'Running') { Stop-Service -Name $sn -Force -ErrorAction SilentlyContinue }
        L "    -> [可选] $sn : $($svc.StartMode) -> Manual"
    } else {
        L "    [待改·可选] $sn : $($svc.StartMode) -> Manual"
    }
    $optCount++
}
if ($optCount -gt 0) { L "[3b] 可选服务: $optCount 项" }
else { L "[3b] 可选服务: 未启用（雷蛇用 -IncludeRazer，123云盘用 -Include123）" }

# ───────────────────── 4. 无用虚拟显示适配器 ─────────────────────
$virtTargets = @('OrayIddDriver Device','MuMu Virtual Display Adapter','GameViewer Virtual Display Adapter')
foreach ($vn in $virtTargets) {
    $dev = Get-PnpDevice -Class Display -ErrorAction SilentlyContinue | Where-Object { $_.FriendlyName -eq $vn }
    if (-not $dev) { continue }
    $backup.pnpDevices += [PSCustomObject]@{ FriendlyName = $vn; InstanceId = $dev.InstanceId; Status = $dev.Status }
    if ($Apply) {
        try {
            Disable-PnpDevice -InstanceId $dev.InstanceId -Confirm:$false -ErrorAction Stop
            L "    -> 已禁用: $vn"
        } catch { L "    !! 禁用失败 $vn : $($_.Exception.Message)" }
    } else {
        L "    [待禁用] $vn ($($dev.InstanceId))"
    }
}
L "[4] 虚拟显示设备处理完"

# ───────────────────── 5. 落盘备份 + 回滚脚本 ─────────────────────
$backup | ConvertTo-Json -Depth 6 | Out-File -FilePath "$backupDir\backup.json" -Encoding UTF8
$log | Out-File -FilePath "$backupDir\optimize.log" -Encoding UTF8

$rollback = @"
# 一键回滚 optimize.ps1 的全部改动 · 需管理员
`$b = Get-Content '$backupDir\backup.json' -Raw | ConvertFrom-Json
# 1) Prefetch
if (`$b.prefetch.EnablePrefetcher_before -ne `$null) {
    Set-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management\PrefetchParameters' -Name EnablePrefetcher -Value `$b.prefetch.EnablePrefetcher_before -Type DWord
    Write-Host "Prefetch 已还原为 `$(`$b.prefetch.EnablePrefetcher_before)"
}
# 2) 启动项
foreach (`$r in `$b.runKeys) {
    New-ItemProperty -Path `$r.Path -Name `$r.Name -Value `$r.Value -PropertyType String -Force | Out-Null
    Remove-ItemProperty -Path `$r.Path -Name ('_disabled_' + `$r.Name) -Force -ErrorAction SilentlyContinue
    Write-Host "启动项已还原: `$(`$r.Name)"
}
# 3) 服务
foreach (`$s in `$b.services) {
    Set-Service -Name `$s.Name -StartupType `$s.StartMode_before -ErrorAction SilentlyContinue
    if (`$s.State_before -eq 'Running') { Start-Service -Name `$s.Name -ErrorAction SilentlyContinue }
    Write-Host "服务已还原: `$(`$s.Name) -> `$(`$s.StartMode_before)"
}
# 4) 虚拟显示设备
foreach (`$d in `$b.pnpDevices) {
    Enable-PnpDevice -InstanceId `$d.InstanceId -Confirm:`$false -ErrorAction SilentlyContinue
    Write-Host "设备已启用: `$(`$d.FriendlyName)"
}
Write-Host "回滚完成，建议重启。"
"@
$rollback | Out-File -FilePath "$backupDir\rollback.ps1" -Encoding UTF8

L ""
L "=== 备份与回滚脚本已写入: $backupDir ==="
L "=== 回滚命令: powershell -NoProfile -ExecutionPolicy Bypass -File `"$backupDir\rollback.ps1`" ==="
if (-not $Apply) { L "=== 这是 DRYRUN，未做任何改动。加 -Apply 执行。 ===" }
