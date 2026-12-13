---
name: unified-reverse
description: "逆向工程中枢：APK/PE/ELF/.NET/前端JS/协议/游戏/固件。触发：逆向/反编译/脱壳/破解/找密码/漏洞分析/病毒分析/固件/Cheat Engine/Frida/jadx/IDA/Ghidra。"
default-enabled: true
---

# Unified Reverse Engineering Hub · 逆向中枢

一把刀，14 个领域。先看路由矩阵，再进领域速查，深水区进 references。

## 0. 工作纪律（每次必读）

1. **授权边界**：只分析已获授权/自有/开源样本。灰产、恶意软件分析仅用于研究识别，不执行破坏性命令。
2. **证据链**：每个结论都要有可复现证据（命令、输出、截图、文件哈希）。结论分级：观察 / 推断 / 确认。
3. **先验证工具**：开工前确认目标工具真实存在（`Get-Command` / `tool-index`），禁止凭记忆猜路径。
4. **先侦察后深挖**：任何目标先做概况（strings/文件类型/入口点/导入表），禁止直接跳进细节。
5. **完成后回填**：产出报告，记录步骤、证据、结论分级。

## 1. 路由矩阵（第一步：判定目标类型）

| 目标类型 | 触发信号 | 主工具链 | 领域速查 |
|---|---|---|---|
| **APK / Android** | .apk、DEX、smali、应用逆向 | jadx + apktool + frida + adb | §3.1 |
| **原生二进制 PE/ELF** | .exe .dll .so .elf .macho | IDA Pro / Ghidra / radare2 | §3.2 |
| **.NET / C#** | PE 含 CLR 头、dnSpy 可开 | dnSpyEx + de4dot | §3.3 |
| **前端 JS** | 网页加密参数、签名、Web 逆向 | js-reverse MCP + DevTools | §3.4 |
| **移动端 iOS** | .ipa、越狱检测、SSL pinning | objection + frida + 工具链 | §3.5 |
| **网络协议** | PCAP、自定义二进制协议、gRPC | Wireshark + 解析脚本 | §3.6 |
| **游戏内存/反作弊** | 游戏修改、ESP、注入、反作弊分析 | Cheat Engine + x64dbg + frida | §3.7 |
| **Flash / SWF 游戏** | .swf、造梦西游/赛尔号等老游戏改版、存档修改 | **JPEXS FFDEC** | §3.8（重点） |
| **游戏引擎** | Unity/Unreal/Godot 资源、SDK 生成 | Dumper-7 / IL2CPPDumper | §3.7 |
| **版本对比** | 新版本符号迁移、补丁差异 | Binary Diff (Bindiff/radiff2) | §3.9 |
| **Go/Rust 二进制** | stripped Go/Rust、pclntab | Ghidra/IDA + 专用恢复 | §3.2 |
| **安全研究严谨性** | 结论需要证据支撑、反幻觉 | rigor 流程 | §4 |

**判定失败时**：用 §2 通用流程先摸轮廓，再回头进矩阵。

## 2. 通用逆向流程（万能骨架）

```
Triage（轮廓）→ Static（静态）→ Dynamic（动态）→ Verify（验证）→ Report（报告）
```

### Step 1: Triage — 摸轮廓（不急着改）
- 文件类型：`file` / PE 头 / `Get-FileHash`
- 字符串：`strings` 找 URL/路径/错误消息/敏感关键词
- 入口点与导入表：加密/网络/文件IO/注册表分类
- 架构与加壳状态：UPX/Themida/VMP/OLLVM 检测

### Step 2: Static — 静态分析
- 按路由矩阵选反编译器
- 先看入口/主逻辑，再跟交叉引用
- 字符串 xref → 关键函数 → 数据流

### Step 3: Dynamic — 动态验证（静态不足时）
- Frida / 调试器 / 抓包
- Hook 关键函数观察参数返回值
- 先打印观察，再决定是否修改

### Step 4: Verify — 验证结论
- 修改后行为是否如预期
- 反编译结果与动态行为是否一致
- 多工具交叉验证（如 jadx + apktool 双读）

### Step 5: Report — 报告
- 入口与关键逻辑位置
- 已确认敏感点（登录/签名/风控/校验）
- 改动清单（如果改了）
- 证据与结论分级

## 3. 领域速查

### 3.1 APK / Android 逆向
工具：`jadx`（Java 反编译）、`apktool`（解包/重打包）、`frida`（动态 Hook）、`adb`
```bash
jadx -d jadx_out app.apk          # Java 层
apktool d app.apk -o apktool_out  # smali + 资源
frida -U -f com.example.app -l hook.js
adb devices && adb logcat
```
流程：Triage(manifest+入口+.so检查) → Java 逻辑 → smali 层 → 重打包签名 → Frida 动态。
patch 重点：`android:exported`、root 检测返回值、登录验证、证书校验。
`.so` 承载核心逻辑时切 §3.2。

### 3.2 原生二进制逆向（PE/ELF）
工具：IDA Pro（首选，65+ MCP 工具）、Ghidra（免费替代）、radare2（CLI 侦察）
流程：
1. 概况：`survey` → 函数数/字符串/段/入口/导入分类
2. 关键函数：`decompile` / `analyze_function`
3. 数据流：`xrefs_to` → `callgraph` → `trace_data_flow`
4. 记录：注释 + 重命名 + 报告
坑：System32 文件无权限→复制到临时目录；加壳 IAT 失败→转动态调试抓 API；不进证据库不深挖结论。
Go/Rust stripped：先恢复 pclntab/module data，再反编译。

### 3.3 .NET / C# 逆向
工具：`dnSpyEx`（反编译+调试+patch）、`de4dot`（脱混淆）
流程：Identify(CLR头) → Detect(DIE识别混淆器) → Deobfuscate(de4dot) → Static → Dynamic → Patch。
混淆器：ConfuserEx / SmartAssembly / Babel / Eazfuscator。
纯 native 二进制不走这里，切 §3.2。

### 3.4 前端 JS 逆向
流程：Observe(页面观察) → Capture(抓包采样) → Rebuild(本地补环境复现) → Patch → DeepDive。
工具：js-reverse MCP、jshookmcp、anything-analyzer、DevTools。
典型场景：签名参数生成链路、加密参数逆向、请求重放。

### 3.5 移动端 iOS/Android 综合
四阶段：信息收集 → 静态分析 → 动态分析 → 网络分析。
绕过速查：SSL pinning（objection/frida）、root/越狱检测、反调试（ptrace/sysctl）。
Android 深水区在 §3.1。

### 3.6 网络协议逆向
工具：Wireshark、scapy、解析脚本。
流程：采集与分诊 → 帧布局还原 → 序列化/加密 → 产物。
覆盖：自定义二进制协议、Protobuf/gRPC、WebSocket 帧。

### 3.7 游戏内存/引擎/反作弊
- 内存：Cheat Engine（扫描/查找/修改）、ReClass.NET（结构重建）
- 注入/Hook：Frida、x64dbg、各种注入方式（user/kernel/hypervisor 分级）
- Unity：IL2CPPDumper / dnSpy / CE Mono Helper
- Unreal：Dumper-7 SDK 生成
- 反作弊对抗：反调试、反汇编、VMP/Themida/OLLVM 脱壳
- 分类体系：User-Mode / Kernel-Mode / Below-OS(DMA/虚拟化)

### 3.8 Flash / SWF 逆向（重点 · 本机已装工具链）
**适用**：造梦西游全系列、赛尔号等 Flash 老游戏逆向、改版制作、存档修改、素材提取。

工具链（已装于 `C:\Users\LENOVO\.hanako\tools\`）：
| 工具 | 用途 | 调用 |
|---|---|---|
| **FFDEC 26.2.1** | SWF 反编译/编辑/重打包 | GUI: `tools\ffdec\ffdec.exe`；CLI: `tools\bin\ffdec-cli.cmd` |
| **soleditor.bat** | SOL 存档编辑 | `tools\ffdec\soleditor.bat` |
| **Temurin JRE 21** | FFDEC 运行环境 | `tools\jdk-21.0.12.1+1-jre\` |

CLI 用法：
```bash
# 反编译 SWF（dump 所有资源到目录）
ffdec-cli -dumpSWF input.swf -dump output_dir
# 导出全部 AS 脚本
ffdec-cli -export script output_dir input.swf
# 导出图片/声音
ffdec-cli -export image output_dir input.swf
ffdec-cli -export sound output_dir input.swf
```
> 注意：`-help` 查看全部命令。GUI 模式适合人工交互分析，CLI 适合批量/脚本化。

Flash 游戏逆向标准流程：
1. 拿到 .swf → FFDEC 打开（GUI 或 CLI dump）
2. 定位逻辑：AS3 脚本树里搜关键词（装备名/金币/血量/等级/掉落）
3. 改数值：直接改 AS3 字节码逻辑或常量
4. 提素材：导出图片/音效/字体
5. 重打包：改完 Save，输出新的 .swf
6. 存档修改：Flash 存档通常为 .sol（SharedObject）→ soleditor 编辑，或改存档码（游戏内复制码）

常见存档位置：游戏所在目录 / `%APPDATA%\Macromedia\Flash Player\#SharedObjects\`。

### 3.9 二进制对比（版本迁移）
工具：Bindiff、`radiff2`。
场景：新版本缺 PDB 时迁移符号、补丁定位、游戏版本更新差异。
流程：选锚点（稳定函数/字符串）→ 比对 → 输出符号迁移表 → 应用。

## 4. 安全研究严谨性（rigor）

- **分层推理**：观察 / 推断 / 结论 分开，不混淆
- **证据支撑**：每个结论挂证据（文件哈希、工具版本、命令、输出）
- **不确定性标注**：推断的结论必须标注"推断"，不伪装成确认
- **反幻觉**：工具输出才是事实；工具失败要记录失败现象，不编造结果
- **多源交叉**：关键结论至少两个工具/方法验证

## 5. 任务完成自检（声称完成前 MUST 通过）

- [ ] 我执行了流程中的步骤，而不是只阅读
- [ ] 工具路径基于验证（Get-Command / tool-index），不是记忆
- [ ] 每个关键结论都有可复现证据（命令/输出/截图）
- [ ] 修改类操作（patch/hook/重打包）说明了改动内容与影响
- [ ] 结论有分级：观察/推断/确认
- [ ] 没有执行未授权的破坏性操作

## 6. 深水区

- APK 详细脚本与自举：见 `references/apk.md`
- 二进制工具列表与坑位：见 `references/binary.md`
- 游戏安全全景：见 `references/game-security.md`
- Flash 专项细节与存档：见 `references/flash.md`
- 严谨性完整流程：见 `references/rigor.md`
- **利用原语判据表（Linux pwn / Windows 缓解）**：见 `references/exploit-primitives.md`——崩溃退出码→缓解机制映射、CFG//GS/CET 的边界与绕过方向、libc base 计算与栈对齐、tcache 投毒公式、补丁差分四步、分析纪律七条

### 6.1 扩展深水库（已失效·2026-11-12 核实）

> ⚠️ **原引的 `%HANAKO%\repos\helm-d\packages\helmd\references\`（声称 362 篇：native 128 / android 35 /
> malware 15 / protocol 15 / toolbox 7 / evidence 11 / web 132 / ai-security 18）经 2026-11-12 全库核实
> 不存在**——`repos\` 下只有两个 loomgrid 仓库，`helm-d` 从未落地。原目录清单保留在此作历史记录，
> 不要再按这些路径 read。
>
> 需要哪些主题就直说，从下面三处取：① 本技能 `references\` 六个分册；
> ② `offensive-*` 技能族（exploit-development / windows-mitigations / crash-analysis /
> basic-exploitation / shellcode / initial-access / edr-evasion / windows-boundaries）；
> ③ 已启用的 `kali-pentest` / `llm-security` / `prompt-injection-review`。
>
> **教训**：md 路径引用从来没进过死链审计（审计只查 .py/.cjs），所以“声称有 362 篇参考”
> 这种空头承诺能活很久。凡在技能里写深水库路径，写完当轮就要 ls 一次。

（`web/` 132 篇与 `ai-security/` 18 篇同 offensive-* 族重叠较大，需要时按路径自取，不在此重复引。）

## 路由上下文

**上游**：skill-orchestrator v14（本技能为逆向领域唯一入口）
**下游**：按路由矩阵分流到各领域速查，再进 references 深水区
**退役技能**：apk-reverse / js-reverse / ida-reverse / ghidra-reverse / radare2 / dotnet-reverse / go-rust-reverse / mobile-reverse / protocol-reverse / binary-diff / game-hacking / reverse-engineering-tools / game-engine-resources / research-rigor 已合并入本技能

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/unified-reverse/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

### 3.8 Flash / SWF 逆向（重点 · 启动器已装，工具本体未安装）

**适用**：造梦西游全系列、赛尔号等 Flash 老游戏逆向、改版制作、存档修改、素材提取。

工具链（⚠️ 2026-10-19 核查：`tools\bin\ffdec-cli.cmd` 启动器存在，但其依赖的 FFDEC 本体与 JRE 均未安装，直接调用会返回 ERR。使用前需先下载放置到下列待安装位置）：
| 工具 | 用途 | 调用 / 待安装位置 |
|---|---|---|
| **FFDEC 26.2.1** | SWF 反编译/编辑/重打包 | 待安装：GUI `tools\ffdec\ffdec.exe`；CLI `tools\ffdec\ffdec-cli.jar`（启动器已有：`tools\bin\ffdec-cli.cmd`） |
| **soleditor.bat** | SOL 存档编辑 | 待安装：`tools\ffdec\soleditor.bat` |
| **Temurin JRE 21** | FFDEC 运行环境 | 待安装：`tools\jdk-21.0.12.1+1-jre\` |

CLI 用法：
```bash
# 反编译 SWF（dump 所有资源到目录）
ffdec-cli -dumpSWF input.swf -dump output_dir
# 导出全部 AS 脚本
ffdec-cli -export script output_dir input.swf
# 导出图片/声音
ffdec-cli -export image output_dir input.swf
ffdec-cli -export sound output_dir input.swf
```
> 注意：`-help` 查看全部命令。GUI 模式适合人工交互分析，CLI 适合批量/脚本化。

Flash 游戏逆向标准流程：
1. 拿到 .swf → FFDEC 打开（GUI 或 CLI dump）
2. 定位逻辑：AS3 脚本树里搜关键词（装备名/金币/血量/等级/掉落）
3. 改数值：直接改 AS3 字节码逻辑或常量
4. 提素材：导出图片/音效/字体
5. 重打包：改完 Save，输出新的 .swf
6. 存档修改：Flash 存档通常为 .sol（SharedObject）→ soleditor 编辑，或改存档码（游戏内复制码）

常见存档位置：游戏所在目录 / `%APPDATA%\Macromedia\Flash Player\#SharedObjects\`。
