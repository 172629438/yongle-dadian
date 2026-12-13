---
name: windows-system-maintenance
description: 'Windows 系统体检、性能诊断与维护：启动耗时归因、预读与快速启动、hypervisor 与休眠、电源方案与睿频实测、临时目录清理、启动项与服务分级、显示色彩、系统文件修复、变更备份回滚。触发：电脑变慢、开机慢、卡顿、清理垃圾、CPU 跑不满、温度高。'
---

# Windows 系统体检与维护

给 agent 消费的操作手册。目标是让每次诊断走同一条可复现的路，产出可核数字，每一项改动都能撤回。

## 开场三问

一次问完，不追问：

1. 症状是什么——慢、卡、热、吵、缺空间，还是只想体检？
2. 最近装过什么、改过什么设置、更新过什么？
3. 现在能不能重启？哪些改动要立刻生效？

完成标准：能判定走「故障归因」还是「例行体检」。

## 铁律一：先查电源方案

**任何「性能不如预期」的报告，第一件事查处理器电源状态。** 这是最隐蔽的限速来源——实测遇到过把 i9-14900HX 锁在 10%（242 MHz）的案例，同时所有硬件指标都显示健康，用户只感觉「启动慢」。

```powershell
powercfg /query SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMAX
powercfg /query SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMIN
powercfg /query SCHEME_CURRENT SUB_PROCESSOR PERFBOOSTMODE
```

判据、常见畸形组合、修法与副作用见 `references/judging.md` 第一节。

完成标准：能说出交流与直流两态下的最大/最小处理器状态值，以及是否具备睿频条件。

## 铁律二：区分「显示值」与「真实值」

任务管理器的处理器速度读 `Win32_Processor.CurrentClockSpeed`，该字段在多数 Intel 平台上不更新，恒等于基频。**不要用它判断 CPU 是否被限速。**

真实频率只看性能计数器：

```powershell
Get-Counter '\Processor Information(_Total)\% Processor Performance'
```

100% = 跑在标称频率；>120% = 正在睿频；<90% = 被压制。全核满载仍停在 100% 说明睿频未生效，与显示值无关。

完成标准：用一个可核的百分比回答「CPU 现在跑在什么状态」。

## 诊断链

按序执行，每步给结论再进下一步。链条顺序刻意如此：从最便宜、最可能是元凶的项开始。

| 步 | 查什么 | 命令/数据源 | 结论形态 |
|---|---|---|---|
| 1 | 处理器电源状态 | 见铁律一 | 有无限速、有无睿频条件 |
| 2 | 启动耗时 | `Get-WinEvent Microsoft-Windows-Diagnostics-Performance/Operational` Id 100/101/102/103/109 | 冷启动毫秒数 + 拖慢启动的进程/驱动/服务 |
| 3 | 预读与快速启动 | `EnablePrefetcher` 注册表值、Prefetch 目录文件数、`powercfg /a` | 预读是否被关、快速启动是否可用 |
| 4 | hypervisor 与休眠 | `HypervisorPresent`、`VirtualizationBasedSecurityStatus`、`hiberfil.sys` | 休眠被谁锁死 |
| 5 | 临时目录体量 | `robocopy <路径> NULL /L /S /NJH /BYTES` | 精确 GB 与文件数 |
| 6 | 启动项与自动服务 | 注册表 Run 键、`Get-CimInstance Win32_Service -Filter "StartMode='Auto'"` | 逐项分级 |
| 7 | 显示配置 | ICC 关联、`Win32_VideoController` 当前模式、显示的适配器清单 | 色彩是否配置、虚拟设备数量 |
| 8 | 系统完整性 | `dism /Online /Cleanup-Image /ScanHealth`、`sfc /verifyonly` | 是否需修复 |

链条可裁剪：症状明确时直接从对应步切入，不必从头跑。但**第 1 步永远先跑**。

完整采集一次性跑：`scripts/collect.ps1`。

完成标准：八步中相关步骤都有数字或明确判定，不存在「无从判断」。

## 分档处置

**只读档**（直接做）：采集、量化、报告。
**可逆档**（做完告知）：改注册表值、改服务启动类型、改电源设置、停用启动项——前提是有备份且有回滚脚本。
**确认档**（先问再做）：删除文件、卸载软件、改 hypervisor 启动项、改 BIOS 层设置、动显示分辨率/刷新率/色域。

回滚协议见 `references/rollback.md`。

## 脚本

| 脚本 | 用途 |
|---|---|
| `scripts/collect.ps1` | 八步诊断一次采完，输出文本摘要 |
| `scripts/junk-audit.ps1` | 临时目录量化，按来源分类，默认只读 |
| `scripts/clean.ps1` | 按阈值清理，`-Apply` 才动手 |
| `scripts/tune.ps1` | 启动项/服务/电源优化，全项备份 + 生成 rollback |
| `scripts/repair.ps1` | DISM/SFC/chkdsk 四步，`-Scan` 只读 |

全部脚本为 UTF-8 with BOM。写入时保持该编码，否则 PowerShell 5.1 会按 GBK 解析导致语法错误。

## 交付

结论先行、数字支撑、判断分级。报告落 `%WORKBENCH%\reports\系统健康报告-<YYYYMMDD>.html`，日志与备份落 `%HANAKO%\_tmp\data\<主题>-<时间戳>\`。

## 参考

- `references/judging.md` — 所有判据阈值、畸形组合、常见误判
- `references/pitfalls.md` — 实测踩过的坑与规避方式
- `references/rollback.md` — 备份清单与回滚脚本模板
