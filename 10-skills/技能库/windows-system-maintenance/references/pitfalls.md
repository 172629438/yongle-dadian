# 踩坑清单

每条都来自实际翻车，不是推测。遇到同类场景先读这一页。

## 一、WMI 的频率字段是假的

`Win32_Processor.CurrentClockSpeed` 在绝大多数 Intel 平台上**不更新**，长期恒等于 `MaxClockSpeed`（基频）。任务管理器「性能」页显示的「速度」就读这个字段。

后果：CPU 被锁在 10% 时它显示 2.42 GHz；CPU 正常睿频到 5.8 GHz 时它还是 2.42 GHz。两种完全相反的状态，显示同一个数字。

正确做法：只看性能计数器 `\Processor Information(_Total)\% Processor Performance`。要判断睿频，必须施加负载后采样全部核心的峰值，因为单核睿频时 `_Total` 平均值会被稀释。

## 二、Python 递归统计会给出假数字

`os.walk` + `stat` 统计几十万文件的目录，脚本必须设超时保护。一旦超时截断，返回的不是「部分结果」，而是**看起来像完整结果的假数字**。

实测案例：同一目录 Python 报 37 GB / 73 万文件（25 秒超时截断），robocopy 报 179.4 GB / 268 万文件。差 4.8 倍，而且前者看起来完全合理。

铁律：目录体量只用 `robocopy /L /S /NJH /BYTES` 或 PowerShell 的原生统计，脚本递归只用于「找文件名规律」这类不需要精确总量的场景。

## 三、PowerShell 5.1 的脚本编码

无 BOM 的 UTF-8 脚本被 PowerShell 5.1 按 GBK 读取，中文字符变成多字节乱码，**会破坏引号和花括号的配对**，报出的错误是「语句块缺少右 }」「Try 语句缺少 Catch」这类与真实原因完全无关的语法错。

固定做法：写 `.ps1` 后立刻转 UTF-8 with BOM。

```python
from pathlib import Path
p = Path(r"...ps1")
b = p.read_bytes()
t = b[3:].decode('utf-8') if b.startswith(b'\xef\xbb\xbf') else b.decode('utf-8')
p.write_bytes(b'\xef\xbb\xbf' + t.encode('utf-8'))
```

`.bat` 例外：绝对不能加 BOM，cmd 会把 BOM 当命令执行。

## 四、`bcdedit` 和 `powercfg` 在 PowerShell 里的引号

`bcdedit /enum {current}` 在 PowerShell 中 `{current}` 会被当脚本块解析，报「指定的项类型无效」。必须写成 `bcdedit /enum "{current}"` 或 `bcdedit /enum '{current}'`。

`powercfg /query` 的中文输出含「当前交流电源设置索引」，用 `Select-String '当前交流'` 时注意编码；更稳的做法是解析 `0x` 后缀并转十进制。

## 五、性能计数器的基准含义

`\Processor Information(_Total)\% Processor Performance` 的 100% 指**标称频率**（基频），不是最大睿频。

- 基频 2419 MHz 的 i9-14900HX，跑在基频 = 100%
- 睿频到 5.8 GHz = 约 240%
- 被限到 10% = 10%

如果你的判据是「100% 就是满血」，会漏掉所有睿频问题。

## 六、临时目录的隐形大户是自动化残留

`playwright_chromiumdev_profile-*` 这类目录每个 20–200 MB，一次网页任务建一个，异常退出不清理。实测一台机器一年攒了 3,666 个、106 GB、140 万文件。

正则要覆盖全部变体：`playwright_chromiumdev_profile|cdp[-_]|HeadlessChrome|*-profile|v10prof|r15f|^rg-|vrfinal|_cdp`。仅匹配 `cdp-` 会漏掉 `cdp_` 下划线版。

正确做法是用固定 `--user-data-dir` 并在任务结束后删除，而不是每次新建。

## 七、hypervisor 的三重连锁

`powercfg /a` 报「快速启动 — 休眠不可用」时，往上追永远是两条路之一：`hiberfil.sys` 不存在，或 hypervisor 在运行。两者常同时存在。

关 hypervisor 前必须确认机器上真的没有：Hyper-V 虚拟机、WSL2 发行版、Docker Desktop、Windows 沙盒。`vmms` 服务在跑不代表有虚拟机，但 `vEthernet (Default Switch)` 存在说明 Hyper-V 平台启用过。

关掉后 VMware 会**变快**（回到原生模式），这与「关了就冲突」的直觉相反。

## 八、VBS 可能空转

`VirtualizationBasedSecurityStatus = 2`（运行中）不代表有保护。同时看：

- `SecurityServicesConfigured` = 0
- `SecurityServicesRunning` = 0
- HVCI `Enabled` 为空
- Credential Guard = 0

四项全空说明 hypervisor 起了但没有任何 VBS 保护在跑——纯代价零收益。这种情况关掉不损失任何安全性。

## 九、NVIDIA「负优化」的真实来源

最常见的不是驱动版本，是 NVIDIA App 的叠加层。实测一台机器上 `NVIDIA Overlay` 有 5 个进程（CEF/Chromium 架构：主进程 + GPU + 渲染 + 网络 + 存储），共占 371 MB。

关掉叠加层或卸载 App、只保留驱动，比换驱动版本有效得多。

判断顺序：先看 App 装没装、叠加层开没开，再讨论驱动版本。

## 十、清理前必须量化，不靠感觉

「清理垃圾」之前先出精确数字：总量、分类、每类最大项、按时间分布的占比。没有数字的清理无法验收，也无法回滚。

实测发现：临时目录里 7 天内的内容往往只占 2–5%，其余全是陈年堆积。这个比例决定了阈值该设 7 天还是 30 天。

## 十一、改动必须自带回滚

任何注册表/服务/启动项改动，动手前把原值写进 `backup.json`，同时生成可执行的回滚脚本。注册表启动项用「改名」而非「删除」（`_disabled_` 前缀），这样原值一个字节不丢。

无法回滚的改动不做，除非用户明确接受。
