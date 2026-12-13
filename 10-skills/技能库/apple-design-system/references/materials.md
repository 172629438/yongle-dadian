# 材质与层级（Liquid Glass 体系）

> 来源：HIG Materials + WWDC25-219「Meet Liquid Glass」+ WWDC25-356 + Adopting Liquid Glass 指南。
> 用法：任何要用"玻璃/材质/深度"的设计，先过本文件的硬规则。

## 框架：两类材质，两个层

苹果平台有两类材质：**Liquid Glass（功能层）** 与 **standard materials（内容层）**。

- **Liquid Glass** = "a digital meta-material that dynamically **bends and shapes light**"（数字元材质：从传统"散射光"进入"弯折光"）——用于 controls / navigation，浮于内容之上，建立功能与内容的视觉层级；
- **standard materials** = ultra-thin / thin / regular / thick（四厚度，不透明度递增）——用于内容层内部的视觉区分。
- 材质定义（HIG 原文）："A material is a visual effect that creates a sense of depth, layering, and hierarchy between foreground and background elements."

## Liquid Glass 本质（原理层）

- **Lensing（透镜化）**："The primary way Liquid Glass visually defines itself."——借透明物体折光的直觉提供层级分离；实时弯折、聚光；
- **材质与动效一体**：交互时"instantly flexing and energizing with light"（有胶状弹性），静止态安静、触摸时激活；
- **不靠淡入淡出**：出现/消失通过调制光弯折（lensing）实现——"Instead of fading"；
- **多层结构**：highlights（随几何与设备运动的光，定义轮廓）＋ shadows（感知背后内容：文字上加深、纯浅色上减淡）＋ illumination（交互时内发光，光晕蔓延到邻近玻璃元件）；
- **自适应**：每层随背后内容持续调整；滚动时阴影加重；必要时小元素独立明暗翻转；大元素（菜单/侧边栏）材质"更厚"（更深阴影、更强折射、更柔散射）。

## 四条硬规则（HIG 原文）

1. **内容层禁用**："Don't use Liquid Glass in the content layer."——内容层元素用 standard materials；
   - 例外：内容层控件的**瞬态交互态**（slider / toggle 激活）可用玻璃外观强调可交互性。
2. **克制使用**："Use Liquid Glass effects sparingly."——优先系统组件（自动获得）；自定义仅限"最重要的功能元素"。
3. **Clear 三条件**（同时满足才用，WWDC25-219）：① 元素位于媒体丰富内容之上；② 内容层可接受暗化层；③ 上方内容粗壮明亮（bold and bright）。
4. **永不 glass on glass**：叠加时上层用 fills / transparency / vibrancy 做成"薄覆盖层"。

## 变体

| 变体 | 特征 | 用途 |
|---|---|---|
| **Regular**（默认） | 全部视觉与自适应效果；任何内容上可读；上面可放任何东西 | 绝大多数场景 |
| **Clear** | 无自适应、永久更透明；需 dimming 层保证符号/文字可读 | 媒体丰富背景（按三条件） |

- **两者永不混用**；
- **亮底上的 Clear**：加 **35% 不透明度暗化层**（HIG 原文："consider adding a dark dimming layer of 35% opacity"）；小足迹元素可用 localized dimming 保留内容鲜艳度。

## 明暗与着色（Tinting）

- 小元素（nav/tab bars）随背后内容**自动明暗翻转**（"flip from light to dark"），其上符号/字形镜像翻转保对比；
- 大元素（menus/sidebars）**不翻转**（翻转会分散注意）、更不透明；
- **Tinting 规则**：只用于强调主操作；**给背景着色，不给符号/文字着色**；不给多个控件的背景着色；"When every element is tinted, nothing stands out."

## Scroll edge effects（滚动边缘效果）

- 与 Liquid Glass 配套：让内容"溶进"背景，UI 视觉上浮（"dissolves the content into the background"）；
- 两样式：**soft**（默认，iOS/iPadOS 为主）/ **hard**（macOS 多；更强、适合无背景文本与固定表头）；
- 规则：非装饰；每视图一个；两式不混搭；只用于浮动 UI 与内容的交界处；
- **替代 1px 分隔线**——"Instead of applying a solid background color beneath controls, use a scroll edge effect."

## 同心圆角（Concentricity · 2026 几何基础）

- 三形状类型：**fixed**（固定半径）/ **capsule**（半高）/ **concentric**（内半径 = 父半径 − 内边距）；
- 嵌套容器圆角**由系统推导**（如 iOS 26 `ConcentricRectangle` API）——杜绝"挤压/外翻"圆角；
- 连续圆角（squircle 感）实为分段贝塞尔逼近（约 3 段/角），G2 为 UI 阈值；**选择性连续**：主轮廓用连续圆角，次级 chrome 保持平凡。

## 工艺细节（"高级感"的隐性处理）

1. **光的方向一致**——亮上缘高光（"光正擦过材质"）；高光随运动；
2. **材料实体化**——玻璃出现 = blur 半径与 scale 同步动画，不是单纯透明度渐变；
3. **从呈现值续动画**——打断后从当前屏幕值继续，不回跳逻辑值；
4. **阴影承担分层**——无外框、以阴影区分前后；玻璃阴影随背后内容调深浅；
5. **illumination 反馈**——交互时从内发光，光晕蔓延到邻近元件；
6. **控件形状随硬件曲率**——窗口圆角与控件圆角同心呼应。

## 批判边界（用玻璃时的防坑）

1. **对比度陷阱**：第三方实测玻璃默认态文字对比度低至 **1.5:1**（WCAG 底线 4.5:1，beta 期数据）——玻璃上文字必须独立校验；
2. **玻璃叠加 = 视觉噪音 + 认知过载**——限制合成层数（复刻经验 ≤4/屏）与模糊半径；
3. **性能降级路径必备**：老设备备磨砂 fallback；尊重 Reduce Transparency（→磨砂/纯色）；
4. **无障碍是方案的一部分**：默认体验先用高对比设计兜底，再谈"可关闭"；
5. 存量项目不必急全量重设计——Apple 留有为期一年的 `UIDesignRequiresCompatibility` 回退开关。
