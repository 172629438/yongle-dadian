# 参数库（Tokens · 可直接用的数值）

> 来源：WWDC23「Animate with springs」+ HIG Typography/Color/Layout/Motion/Accessibility + 社区复刻经验（标注来源等级）。
> 用法：设计时直接取数；"要好看"= 翻译成可执行参数。

## 一、动效

→ 完整动效规范已升级为独立文件：**`references/motion.md`**（弹簧双参数 / 取值判据 / 三条打断铁律 / 转场纪律 / 多模态同步 / web 时长映射）。

## 二、排版（iOS Dynamic Type · 默认 Large 档）

| Style | Weight | Size (pt) | Leading (pt) | Emphasized |
|---|---|---|---|---|
| Large Title | Regular | 34 | 41 | Bold |
| Title 1 | Regular | 28 | 34 | Bold |
| Title 2 | Regular | 22 | 28 | Bold |
| Title 3 | Regular | 20 | 25 | Semibold |
| Headline | Semibold | 17 | 22 | Semibold |
| Body | Regular | 17 | 22 | Semibold |
| Callout | Regular | 16 | 21 | Semibold |
| Subhead | Regular | 15 | 20 | Semibold |
| Footnote | Regular | 13 | 18 | Semibold |
| Caption 1 | Regular | 12 | 16 | Semibold |
| Caption 2 | Regular | 11 | 13 | Semibold |

- 行距 ≈ 字号 × 1.2–1.3；**避开 Light / Thin / Ultralight**（细字重必须配更大字号）；
- tracking 随字号动态调整（大字负字距、正文近 0；17–28pt 平滑插值无硬断点）；
- **3 行以上避免 tight leading**；宽栏长文用松 leading；
- 支持 Dynamic Type 至 **200%**（watchOS 140%）；字号变化时保持层级相对关系、优先保正文；
- 平台默认字号：iOS 17（最小 11）/ macOS 13（10）/ tvOS 29（23）/ visionOS 17（12）/ watchOS 16（12）。

## 三、布局、间距、命中区

- **25 条布局要点**（HIG Layout 摘要）：按重要性排阅读顺序（上/前缘优先）；对齐=关联、缩进=从属；渐进披露；**布局决策依据 size class 而非设备型号/朝向**；为文字放大预留重排（堆叠、减列、勿截断）；
- **命中区**：按钮 ≥ **44×44pt**（visionOS **60×60pt**）；相邻按钮中心距 ≥ 60pt（visionOS）；
- **间距**：有边框元素周围 ~**12pt**；无边框元素周围 ~**24pt**；
- **安全区参数**：tvOS 上下 **60pt** / 左右 **80pt**；visionOS 一行控件 ≤3（无符号）/ ≤2（带文字）；
- 内容延伸到 sidebars / toolbars / tab bars 之下（全屏背景填满）。

## 四、色彩

- **语义化**："Each dynamic color is semantically defined by its purpose, rather than its appearance."——按用途用色，不按外观；不重定义系统语义色；
- **自定义色交付三态**：light + dark + increased contrast（IC 需"显著更高"区分度）——即使 app 只有单模式也提供 light/dark（支持 Liquid Glass 自适应）；
- **不硬编码系统色值**（值为参考，随版本浮动）；
- **12 系统色 × 4 态**（Red/Orange/Yellow/Green/Mint/Teal/Cyan/Blue/Indigo/Purple/Pink/Brown；完整 RGB 表见深层档案 源档案 reports/04-apple-hig.md（另一台实例，本机未同步））；
- **系统灰 6 档**（浅色模式）：142 / 174 / 199 / 209 / 229 / 242（RGB 均值 142,142,147 → 242,242,247）；
- **Liquid Glass 着色**：只在主操作/状态指示等真正需要强调处；给背景着色而非符号/文字；
- **广色域**：sRGB 保真 + Display P3 增强（16 bits/通道、PNG 导出）；
- 颜色永不是唯一信息通道。

## 五、无障碍（数值底线）

- 文本放大 ≥ **200%**；
- 对比度：WCAG AA（**4.5:1**）为玻璃上文字的可读性底线参考；
- 三开关必覆盖：Reduce Transparency / Reduce Motion / Increased Contrast；
- 提供多通道反馈（视觉 + 触觉 + 音频）；不自动播放；时间限制最小化。

## 六、性能预算（第三方复刻经验 · 来源等级：中）

- 每屏合成层 ≤ **4**；模糊半径 iPhone ≤ **40px**、iPad / Mac ≤ **60px**；
- 玻璃套数限制（"一层主玻璃原则"）；旧设备磨砂降级；
- 游戏：30–60fps 流畅标准；默认设置即好看；玩家可调性能/省电模式。

## 七、三域补充数值（HIG Patterns / Inputs / Technologies · 2026-10-16）

| 数值 | 值 | 来源 |
|---|---|---|
| visionOS 眼动间距 | 元素边缘 ≥16pt 或中心距 ≥60pt | Eyes |
| Sign in with Apple 按钮比例 | 标题字号 = 按钮高度 43%；按钮高 = 字号 233%；默认高 44pt | Sign in with Apple |
| 游戏虚拟控件 | 常用 ≥44×44pt；次级（菜单）≥28×28pt | Game controls |
| 视频缩略图轨道 | 缩略图宽 160px；短片 ≤30s；交互覆盖 ≥0.5s 延迟 | Playing video |
| 评分请求系统限制 | 3 次 / 365 天（系统自动） | Ratings and reviews |
| 触觉九类型 | Notification / Up / Down / Success / Failure / Retry / Start / Stop / Click | Playing haptics |
| Tooltip 长度 | 60–75 字符上限；sentence case | Offering help |
| Wallet 图像规格 | logo / 产品图 300×300px 不透明底 PNG/JPEG | Wallet |
| 音频编码 | 64 kbps HE-AAC | Playing audio |
| 时间敏感通知窗口 | 当下或 1 小时内 | Managing notifications |
