# 资源清单与取用通道

> 来源：Apple Design Resources / Fonts / SF Symbols 官方页 + WWDC 视频库（2026-10 采样）。
> 用法：做苹果风设计时直接从这里取资产；采集更新时用"通道提示"。

## 官方资源（可直接拿）

**UI Kits（Figma / Sketch · 官方持续更新）**：
- iOS & iPadOS 27：Figma `figma.com/community/file/1651309003795292092`｜Sketch（2026-09-17 更新）
- macOS 27：Figma `figma.com/community/file/1651309434229735362`
- watchOS 26：Figma `figma.com/community/file/1540060090060216489`
- visionOS 26：Figma `figma.com/community/file/1540071341298017505`
- tvOS 18：Sketch + 模板 DMG
- App Icon Template：Figma / Sketch / Photoshop+Illustrator

**字体（官方免费 · 公开直链无需账号）**：
- SF Pro（iOS/iPadOS/macOS/tvOS）· SF Compact（watchOS）· SF Mono · New York · SF Arabic / Armenian / Georgian / Hebrew
- 入口：`developer.apple.com/design/resources/` → Fonts（.dmg 公开直链、无需账号；**许可红线（原文核过）：仅为运行在 Apple 系统上的产品做 UI 稿——禁止 embed、禁止用于网站内容、禁止再分发**）。Web 产出继续走 `-apple-system` 栈不带字体文件；本机已存 SF Mono 等样本于 `%TEMP%\apple-rc-probe`（对照用）

**符号与图标**：
- SF Symbols 27：**7000+ 符号**、9 字重 × 3 尺度、4 渲染模式、多层动画——需 macOS Sonoma+ 工具链；
  - **SF Symbols 7 动画工具箱**（WWDC25-337）：Draw（笔画绘制）/ Variable Draw（变量状态绘制）/ Gradients（渐变渲染）/ **Magic Replace**（符号间智能替换动画）/ Annotations 全套语法。
- Icon Composer（2 beta）：Liquid Glass 分层图标制作（单一设计 → 多平台多层图标）。
- **技术图标与合规素材**（HealthKit / HomeKit / Game Center 等系统级图标）：Apple Design Resources `#technologies` 区；使用规范（非交互、配对文字、最小留白 1/10 高度）见 `references/technologies.md`。

**其他**：Product Bezels（设备机身模板）· Parallax Previewer（tvOS/visionOS）· 技术模板 20+ 套（Apple Pay / Live Activities / Wallet / TipKit 等，Figma/Sketch）。

## WWDC 必看（免费在线 · developer.apple.com/videos）

Top 6：
1. **Designing Fluid Interfaces**（2018，WWDC18）——交互物理的圣经（弹簧/动量/手势）；
2. **Principles of Great Design**（2026，WWDC26-250）——8 原则重新立宪；
3. **The details of UI typography**（2020）——字体排印细节；
4. **Get to know the new design system**（2025，WWDC25-356）——新设计体系总纲（三形状/scroll edge）；
5. **Meet Liquid Glass**（2025，WWDC25-219）——Liquid Glass 原理（lensing/变体/三条件）；
6. **The Qualities of Great Design**（2018）——设计质量哲学。

## 社区资源（web 化 / 复刻）

**即插即用（MIT · 2026-10 实测可达，详见 reports/18）**：
- **rdev/liquid-glass-react**（6406★）——Liquid Glass React 组件（WebGL），npm 可装；
- **sakofchit/system.css**（3908★）——复古 System 6 风格单文件 CSS，`<link>` 即用；
- **PuruVJ/macos-web**（2679★）——macOS 桌面全克隆（窗口 chrome / 动效节奏参考库）；
- **aka-kika/hig-mcp**（MCP 服务）——**WWDC25 修正过的真实色值**（系统蓝已非 #007AFF），离线可用，色板校准优先查它；
- 备选：shuding/liquid-glass（1197★）· dashersw/liquid-glass-js（1456★）· alexkaessner/macOS-UI-Kit（636★）；
- 注意：elrumo/macOS_Big_Sur_icons_replacements 为 **GPL-3.0（传染性）+ 第三方商标**，采用前先评估；Innei/apple-uikit-colors 无 LICENSE 文件，先别商用。

- **emilkowalski apple-design skill**（GitHub raw）——Apple 设计知识的 web 化最佳蒸馏（弹簧/Motion/Framer 映射）；
- **Framework7**（MIT）· **cupertino_ui**（Flutter 包）· Ionic——开源 iOS 风组件集；
- Figma 社区 iOS 26/27 kit（社区版）；
- `nathangitter/fluid-interfaces`——WWDC18 八 demo 源码。

## 采集通道提示（复用价值高）

- **HIG 与 Apple 文档站的官方 `.md` 直链**：任意 `developer.apple.com/design/human-interface-guidelines/<slug>` 加 `.md` 后缀即得干净 Markdown 全文（无需渲染）——本项目 60+ 页全走此通道；
- **WWDC 视频页** HTML 内嵌带时间戳逐句文字稿（`<span data-start="秒数">`），可正则提取全文；
- `design/whats-new/` 与 `design/resources/` 无 .md 通道，普通抓取即可（Markdown 化结果可读）；
- Apple Newsroom 新闻稿可直接抓取。
- **Windows 端解包链（2026-10-16 已打通）**：官方素材均为 .dmg；本机已装 7-Zip 26.04，全链路实测通——`7z x <.dmg>` → hfs → `*.pkg`(XAR) → `Payload`(gzip) → cpio → 资产文件（SF Mono 12 字体已实拆落地 `%HANAKO%\assets\apple-samples\`，批处理命令示例见该目录 README）。

## 深层档案（本技能的证据层）

> ⚠️ **源档案在另一台实例（公司那台，用户目录 Administrator），本机未同步。**
> 下列文件清单仅作追溯依据，不在本机，**不要按这些路径 read**。
> 本机对应成品在 `%HANAKO%\design-systems\apple\`（13 卷）与本技能 `references\`（9 篇）。
> 2026-11-12 核实：`projects\distill-opus55-apple-20261016\` 本机不存在。

原档案含（仅供追溯，不在本机）：

- reports/04-apple-hig.md（HIG 全解 · 56 条可蒸馏要点）
- reports/05-apple-philosophy.md（哲学 / 字体 / 动效 / 资源全解）
- reports/raw/04-*（60+ HIG 章节原文 + 8 份 WWDC 全文字稿）
- reports/raw/05-*（12 份哲学/工艺底稿）
- distillation/03-apple-design-system.md（蒸馏总纲）
- distillation/04-design-arena-baselines.md（参考图转实现 / 任务 brief 条款库）
- reports/17-opus55-increment-capture.md（增量搜捕 18 条）
- reports/18-apple-resources-inventory.md（资源直采清单 · 逐项实测可达性）
