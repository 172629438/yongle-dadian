# 回滚协议

改动一旦发生，回滚路径必须已经存在。这不是事后补救，是动手前的准入条件。

## 一、备份清单

每类改动对应必须记录的原值：

| 改动类型 | 备份位置 | 内容 |
|---|---|---|
| 注册表值 | `backup.json` 的 `prefetch` / 自定义段 | 键路径、值名、原始值、类型 |
| 启动项 | `backup.json` 的 `runKeys` | 注册表路径、值名、完整命令行 |
| 服务启动类型 | `backup.json` 的 `services` | 服务名、原 StartMode、原 State |
| PnP 设备 | `backup.json` 的 `pnpDevices` | FriendlyName、InstanceId、原 Status |
| BCD | `bcd-before.txt` | `bcdedit /enum {current}` 全文 |
| 电源方案 | `fix.log` | 每项的 AC/DC 原值 |
| ICC 关联 | `icc.log` | 原关联记录或「无关联」 |

目录命名：`%HANAKO%\_tmp\data\<主题>-<yyyyMMdd-HHmmss>\`

## 二、回滚脚本模板

每次改动都生成同名目录下的 `rollback.ps1` / `restore-*.ps1`，内容按改动类型拼装。

### 注册表值

```powershell
Set-ItemProperty -Path '<键路径>' -Name '<值名>' -Value <原值> -Type DWord
```

### 启动项（改名式）

```powershell
foreach ($r in $b.runKeys) {
    New-ItemProperty -Path $r.Path -Name $r.Name -Value $r.Value -PropertyType String -Force | Out-Null
    Remove-ItemProperty -Path $r.Path -Name ('_disabled_' + $r.Name) -Force -ErrorAction SilentlyContinue
}
```

### 服务

```powershell
foreach ($s in $b.services) {
    Set-Service -Name $s.Name -StartupType $s.StartMode_before
    if ($s.State_before -eq 'Running') { Start-Service -Name $s.Name }
}
```

### PnP 设备

```powershell
foreach ($d in $b.pnpDevices) {
    Enable-PnpDevice -InstanceId $d.InstanceId -Confirm:$false
}
```

### hypervisor

```powershell
bcdedit /set hypervisorlaunchtype auto
```

### 休眠

```powershell
powercfg /h off          # 关闭休眠并删除 hiberfil.sys，回收约内存 40% 空间
```

### 电源方案

```powershell
powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMAX 100
powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMIN 5
powercfg /setactive SCHEME_CURRENT
```

### ICC 色彩

```powershell
# 切回 sRGB
powershell -File scripts\set_icc.ps1 -Profile sRGB
```

## 三、生效时机

| 改动 | 生效方式 |
|---|---|
| 注册表值 | 部分立即，多数需重启 |
| 服务启动类型 | 立即 |
| 启动项 | 下次登录 |
| BCD hypervisor | 重启 |
| 电源方案 | 立即（`powercfg /setactive`） |
| ICC 关联 | 重启或注销 |
| PnP 设备禁用 | 立即 |
| 预读 | 重启后开始重建缓存，第二次开机才见效 |

**必须提前告知用户**：预读恢复后第一次开机不会变快（缓存为空），第二次起才是真实速度。不说这句，用户会以为优化失败。

## 四、验证回滚是否真的有效

回滚脚本生成后，至少验证一次语法：

```powershell
$err = $null; $tok = $null
[void][System.Management.Automation.Language.Parser]::ParseFile($path, [ref]$tok, [ref]$err)
if ($err.Count -eq 0) { 'PARSE_OK' } else { $err | ForEach-Object { $_.Message } }
```

回滚执行后，用与改动时相同的采集命令复查，确认值已回到原状。

## 五、不可回滚的操作

这些默认不做，除非用户明确接受：

- 删除文件（临时目录清理是特例，但也要先出量化清单并得到确认）
- 卸载软件
- 修改 BIOS / EC 设置
- 更换驱动版本（可回滚但需持旧安装包）
- 系统重装 / 升级
