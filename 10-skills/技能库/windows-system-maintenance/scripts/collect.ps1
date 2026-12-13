param([string]$OutDir = "")
$ErrorActionPreference = 'SilentlyContinue'
if (-not $OutDir) {
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $OutDir = Join-Path $env:TEMP "syscheck-$stamp"
}
New-Item -ItemType Directory -Path $OutDir -Force | Out-Null
$lines = New-Object System.Collections.ArrayList
function W($s) { [void]$lines.Add([string]$s); Write-Host $s }

function GetIdx($alias) {
    $t = powercfg /query SCHEME_CURRENT SUB_PROCESSOR $alias 2>$null | Out-String
    $ac = ($t -split "`r?`n" | Where-Object { $_ -match '当前交流电源设置索引|Current AC Power Setting' } | Select-Object -First 1)
    $dc = ($t -split "`r?`n" | Where-Object { $_ -match '当前直流电源设置索引|Current DC Power Setting' } | Select-Object -First 1)
    return @{
        AC = if ($ac) { [Convert]::ToInt32((($ac -split '0x')[-1]).Trim(), 16) } else { $null }
        DC = if ($dc) { [Convert]::ToInt32((($dc -split '0x')[-1]).Trim(), 16) } else { $null }
    }
}

W "=== 0. 环境 ==="
$os = Get-CimInstance Win32_OperatingSystem
$cpu = Get-CimInstance Win32_Processor
W ("  " + $os.Caption + " Build " + $os.BuildNumber + "  装机 " + $os.InstallDate)
W ("  " + $cpu.Name.Trim() + "  " + $cpu.NumberOfCores + "C/" + $cpu.NumberOfLogicalProcessors + "T")
W ("  内存 " + [math]::Round($os.TotalVisibleMemorySize/1MB,1) + " GB  可用 " + [math]::Round($os.FreePhysicalMemory/1MB,1) + " GB")
W ("  本次开机 " + $os.LastBootUpTime + "  已运行 " + [math]::Round(((Get-Date)-$os.LastBootUpTime).TotalHours,1) + " 小时")

W ""
W "=== 1. 处理器电源状态（铁律一）==="
foreach ($a in @('PROCTHROTTLEMAX','PROCTHROTTLEMIN','PERFBOOSTMODE','PERFEPP')) {
    $v = GetIdx $a
    W ("  " + $a.PadRight(16) + " AC=" + $v.AC + "  DC=" + $v.DC)
}
$perf = (Get-Counter '\Processor Information(_Total)\% Processor Performance' -ErrorAction SilentlyContinue).CounterSamples
if ($perf) { W ("  当前性能比 = " + [math]::Round($perf[0].CookedValue,1) + "%  (100%=基频, >120%=睿频中)") }
W ("  WMI 报告 CurrentClockSpeed = " + $cpu.CurrentClockSpeed + " MHz  ← 任务管理器显示值，不可信")

W ""
W "=== 2. 启动耗时 ==="
$log = 'Microsoft-Windows-Diagnostics-Performance/Operational'
$boot = Get-WinEvent -FilterHashtable @{LogName=$log; Id=100} -MaxEvents 8 -ErrorAction SilentlyContinue
if ($boot) {
    foreach ($e in $boot) {
        $x = [xml]$e.ToXml(); $d = @{}
        foreach ($n in $x.Event.EventData.Data) { $d[[string]$n.Name] = [string]$n.'#text' }
        W ("  " + $e.TimeCreated.ToString('MM-dd HH:mm') + "  Boot=" + $d['BootTime'] + "ms  MainPath=" + $d['MainPathBootTime'] + "ms")
    }
} else { W "  无记录（日志被关闭或清空）" }
foreach ($id in 101,102,103,109) {
    $evs = Get-WinEvent -FilterHashtable @{LogName=$log; Id=$id} -MaxEvents 5 -ErrorAction SilentlyContinue
    if ($evs) {
        W ("  --- Id $id ---")
        foreach ($e in $evs) {
            $x = [xml]$e.ToXml(); $d = @{}
            foreach ($n in $x.Event.EventData.Data) { $d[[string]$n.Name] = [string]$n.'#text' }
            W ("    " + $e.TimeCreated.ToString('MM-dd') + " " + $d['Name'] + $d['FriendlyName'] + $d['ServiceName'] + " 拖慢 " + $d['DegradationTime'] + "ms")
        }
    }
}

W ""
W "=== 3. 预读与快速启动 ==="
$pf = Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management\PrefetchParameters'
W ("  EnablePrefetcher = " + $pf.EnablePrefetcher + "  (3=正常, 0=关闭)")
W ("  Prefetch 文件数 = " + @(Get-ChildItem 'C:\Windows\Prefetch' -Filter '*.pf' -Force).Count)
$hb = Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Power'
W ("  HiberbootEnabled = " + $hb.HiberbootEnabled)
W ("  hiberfil.sys 存在 = " + (Test-Path 'C:\hiberfil.sys'))
W "  --- powercfg /a ---"
((powercfg /a) | Out-String).Trim().Split("`n") | ForEach-Object { W ("  " + $_.Trim()) }

W ""
W "=== 4. hypervisor 与 VBS ==="
$cs = Get-CimInstance Win32_ComputerSystem
W ("  HypervisorPresent = " + $cs.HypervisorPresent)
$dg = Get-CimInstance -Namespace root\Microsoft\Windows\DeviceGuard -ClassName Win32_DeviceGuard
W ("  VBS_Status = " + $dg.VirtualizationBasedSecurityStatus + "  (0=off 2=running)")
W ("  SecurityServicesConfigured = " + ($dg.SecurityServicesConfigured -join ','))
W ("  SecurityServicesRunning = " + ($dg.SecurityServicesRunning -join ','))
foreach ($s in @('vmms','vmcompute')) {
    $x = Get-Service $s -ErrorAction SilentlyContinue
    if ($x) { W ("  服务 " + $s + " = " + $x.Status) }
}

W ""
W "=== 5. 临时目录体量 ==="
$tmp = $env:TEMP
$rc = robocopy $tmp NULL /L /S /NJH /BYTES /NFL /NDL /NC /NS /NP /R:0 /W:0 2>$null
$bl = $rc | Select-String -Pattern '^\s+Bytes :'
$fl = $rc | Select-String -Pattern '^\s+Files :'
$dl = $rc | Select-String -Pattern '^\s+Dirs :'
if ($bl) {
    $bv = [int64](($bl.ToString() -split '\s+') | Where-Object { $_ -match '^\d+$' } | Select-Object -First 1)
    W ("  " + $tmp + " = " + [math]::Round($bv/1GB,2) + " GB")
}
if ($fl) { W ("  文件数: " + (($fl.ToString() -split '\s+') | Where-Object { $_ -match '^\d+$' } | Select-Object -First 1)) }
if ($dl) { W ("  目录数: " + (($dl.ToString() -split '\s+') | Where-Object { $_ -match '^\d+$' } | Select-Object -First 1)) }

W ""
W "=== 6. 启动项与服务 ==="
$runCount = 0
foreach ($k in @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run','HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run','HKLM:\SOFTWARE\Wow6432Node\Microsoft\Windows\CurrentVersion\Run')) {
    if (Test-Path $k) {
        $props = (Get-ItemProperty $k).PSObject.Properties | Where-Object { $_.Name -notlike 'PS*' -and $_.Name -notlike '_disabled_*' }
        foreach ($p in $props) { W ("  REG " + $p.Name); $runCount++ }
    }
}
W ("  注册表启动项合计 = " + $runCount)
$autoSvc = @(Get-CimInstance Win32_Service -Filter "StartMode='Auto'")
W ("  自动启动服务 = " + $autoSvc.Count + " 个")

W ""
W "=== 7. 显示配置 ==="
$vc = Get-CimInstance Win32_VideoController | Where-Object { $_.Name -notmatch 'Virtual|Idd|Basic' }
$vc | ForEach-Object {
    W ("  " + $_.Name + "  " + $_.CurrentHorizontalResolution + "x" + $_.CurrentVerticalResolution + "@" + $_.CurrentRefreshRate + "Hz " + $_.CurrentBitsPerPixel + "bpp  " + $_.Status)
}
W ("  显示适配器总数 = " + @(Get-PnpDevice -Class Display).Count)
Get-PnpDevice -Class Display | ForEach-Object { W ("    " + $_.Status + " | " + $_.FriendlyName) }
$assoc = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ICM\ProfileAssociations\Display' -ErrorAction SilentlyContinue
$acv = if ($assoc) { ($assoc.PSObject.Properties | Where-Object { $_.Name -notlike 'PS*' }).Count } else { 0 }
W ("  ICC 关联数 = " + $acv + "  (0 = 走系统默认 sRGB)")

W ""
W "=== 8. 硬件与磁盘 ==="
Get-PhysicalDisk | ForEach-Object { W ("  " + $_.FriendlyName + " " + $_.MediaType + " " + $_.BusType + " 健康=" + $_.HealthStatus) }
Get-Volume | Where-Object DriveLetter | ForEach-Object { W ("  " + $_.DriveLetter + ": 空闲 " + [math]::Round($_.SizeRemaining/1GB,1) + " / " + [math]::Round($_.Size/1GB,1) + " GB") }
W ("  TRIM: " + ((fsutil behavior query DisableDeleteNotify) -join ' '))

$outFile = Join-Path $OutDir 'collect.txt'
$lines | Out-File -FilePath $outFile -Encoding UTF8
Write-Host ""
Write-Host ("报告已存: " + $outFile)
