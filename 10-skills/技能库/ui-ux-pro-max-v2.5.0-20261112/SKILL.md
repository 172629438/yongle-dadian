---

name: ui-ux-pro-max
description: "设计参考数据层：50+ 视觉风格、161 配色方案、57 字体搭配。被 huashu-design、aethel-redesign 等设计技能调用取数据。设计技能需要配色/字体/风格参考数据时触发。不作为独立设计工具、不直接出设计、不用于非视觉任务。英文触发：color / font / style reference data。"
license: MIT
default-enabled: true
---

# UI/UX Pro Max (DeepSeek-Adapted)

## Design System Scoring (Replaces Subjective Aesthetic Judgment)

### Color Harmony Score (0-100)
Compute these metrics rather than relying on visual judgment:

```python
import colorsys, math

def score_palette(colors_hex: dict) -> dict:
    """Input: {'BG_MAIN': '#F0EDE6', 'ACCENT': '#4A7FB5', ...}"""
    hsl_colors = {}
    for name, h in colors_hex.items():
        if h.startswith('#'):
            r, g, b = int(h[1:3],16)/255, int(h[3:5],16)/255, int(h[5:7],16)/255
            hsl_colors[name] = colorsys.rgb_to_hls(r, g, b)

    hues = [c[0] for c in hsl_colors.values()]
    lights = sorted([c[1] for c in hsl_colors.values()])
    sats = [c[2] for c in hsl_colors.values()]

    # Hue entropy (how evenly distributed, max = log2(12) ≈ 3.58)
    hist = [0]*12
    for h in hues: hist[int(h*12)%12] += 1
    n = len(hues)
    hue_entropy = -sum((c/n)*math.log2(max(c/n, 1e-9)) for c in hist if c>0)
    hue_score = min(hue_entropy / math.log2(12), 1.0) * 100

    # Luminance gradient R²
    x = list(range(len(lights))); mx = sum(x)/n; my = sum(lights)/n
    ss_xy = sum((xi-mx)*(yi-my) for xi,yi in zip(x,lights))
    ss_xx = sum((xi-mx)**2 for xi in x); ss_yy = sum((yi-my)**2 for yi in lights)
    luma_r2 = (ss_xy**2)/(ss_xx*ss_yy) if ss_xx*ss_yy else 0
    luma_score = luma_r2 * 100

    # Saturation coherence
    sat_std = (sum((s - sum(sats)/n)**2 for s in sats)/n)**0.5 if sats else 1
    sat_score = max(0, (1 - sat_std)) * 100

    # Palette size: 5-12 colors ideal
    size = len(colors_hex)
    size_score = min(size/8, 1.0)*100 if size<=12 else max(0,100-(size-12)*8)

    overall = hue_score*0.25 + luma_score*0.3 + sat_score*0.2 + size_score*0.25

    return {
        'hue_distribution_score': round(hue_score, 1),
        'luminance_progression_score': round(luma_score, 1),
        'saturation_coherence_score': round(sat_score, 1),
        'palette_size_score': round(size_score, 1),
        'overall_color_score': round(overall, 1),
        'verdict': 'EXCELLENT' if overall>=80 else 'GOOD' if overall>=65 else 'ADEQUATE' if overall>=50 else 'NEEDS_WORK'
    }
```

### Typography Score (0-100)

| Metric | Formula | Ideal Range |
|--------|---------|-------------|
| Scale factor | heading_size / body_size | 1.25 (major third), 1.33 (perfect fourth), 1.5 (golden) |
| Weight hierarchy | count(distinct font-weight values) | 2-4 |
| Line height ratio | line-height / font-size | 1.4-1.6 for body, 1.1-1.3 for headings |
| Contrast between levels | heading_weight / body_weight | ≥2 weights apart |
| Consistency | stddev(line-height values) | <0.15 |

### Spacing Score (0-100)
Check if spacing values form a ratio scale (geometric progression):
- `[4, 8, 16, 24, 32, 48]` → ratio is 2x or 1.5x → GOOD
- `[3, 7, 15, 22, 41]` → no clear ratio → NEEDS_WORK

### Layout Score (0-100)
- Element density: elements / (viewport_width * viewport_height / 10000). Ideal: 1-3 per 10K px²
- Negative space ratio: (total_area - sum_element_areas) / total_area. Ideal: 0.4-0.7
- Symmetry score: compare left-half vs right-half element distribution

## Comprehensive Design Health Report

Generate a single structured output:
```yaml
design_health:
  color_score: {hue, luma, sat, size, overall, verdict}
  typography_score: {scale, weight_hierarchy, line_height, contrast, overall}
  spacing_score: {ratio_scale, consistency, overall}
  layout_score: {density, negative_space, symmetry, overall}
  accessibility_score: {wcag_contrast, keyboard_nav, screen_reader, overall}
  total_score: weighted_average of above
```

## Style Selection (Data-Driven)
Instead of "choose a style that feels right", match against metrics:
- Need high contrast + clear hierarchy → Minimal Swiss style
- Need warmth + organic feel → Washi/Brutalist hybrid
- Need technical precision → Monospace + rigid grid

---

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/ui-ux-pro-max/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

## 10 类硬规则速览（2026-10-19 从 `src/.../quick-reference.md` 提炼；完整 200+ 条在参考层）

参考层那份是 **200+ 条逐条规则**，按优先级分 10 类。下面是每类最硬、最容易翻车的几条，动手前先过一遍：

| 优先级 | 类别 | 最硬的几条 |
|---|---|---|
| 1 CRITICAL | 无障碍 | 正文对比 **4.5:1**（大字 3:1）/ 焦点环 2–4px 不得删 / 图标按钮必须有 aria-label / **不得只靠颜色传信息** / 支持系统字号缩放 / 尊重 reduced-motion |
| 2 CRITICAL | 触控交互 | 目标 **44×44pt**（Material 48dp）/ 目标间距 **≥8px** / 主交互不依赖 hover / 异步按钮禁用+转圈 / **手势类交互必须给可见替代控件** |
| 3 HIGH | 性能 | 图片声明宽高或 aspect-ratio（**CLS <0.1**）/ 字体 `font-display: swap` / 列表 >50 项虚拟化 / 每帧 <16ms / **>1s 用骨架屏不用长转圈** |
| 4 HIGH | 风格选择 | **不用 emoji 当图标**（用 SVG）/ 阴影·模糊·圆角要与风格匹配 / 同一产品只用一套图标族 / 每屏**只有一个主 CTA** / 明暗主题同步设计 |
| 5 HIGH | 布局响应 | 移动优先 / 断点成体系（375/768/1024/1440）/ 移动正文 **≥16px**（否则 iOS 自动放大）/ 行长移动 35–60 字、桌面 60–75 / **移动端禁横向滚动** / 移动端优先用 `min-h-dvh` |
| 6 MEDIUM | 字体与色彩 | 行高 **1.5–1.75** / 字阶成套（12/14/16/18/24/32）/ **用语义 token 不在组件里写裸 hex** / 暗色用去饱和亮化变体而不是反色 / 数据列与计时器用**等宽数字** |
| 7 MEDIUM | 动效 | 微交互 **150–300ms**，复杂≤400ms，**禁 >500ms** / 只动 transform/opacity / **进 ease-out、出 ease-in**，退出≈进入 60–70% / stagger 30–50ms / **动画可被用户中断，动画期间不得阻塞输入** / 模态从触发源长出 / 前进左上行、后退右下行 |
| 8 MEDIUM | 表单反馈 | 可见 label（**不得只靠 placeholder**）/ 错误显示在字段下方且**含原因+修法** / **blur 时校验不在每次按键** / 多错顶部汇总+锚点 / 提交失败自动聚焦第一个无效项 / 破坏性动作二次确认+可撤销 / 长表单自动存草稿 / toast 3–5s 自动消失且不抢焦点 |
| 9 HIGH | 导航 | 底部导航 **≤5 项且图标+文字**（图标单独伤发现性）/ 抽屉只做二级导航 / **返回可预期且恢复滚动与输入** / 关键屏可深链 / **≥1024px 优先侧栏** / 同一层级禁混用 Tab+侧栏+底栏 / **模态框不做主导航** / 破坏性动作（删号/登出）与常规项分离 |
| 10 LOW | 图表 | 饼图 **>5 类改柱状** / **禁红绿单配**（色盲）/ 数据线对背景 ≥3:1、标签 ≥4.5:1 / **必须给表格替代**（屏幕阅读器）/ 图例可见且可点击切换 / 1000+ 点聚合或下钻 / 网格线低对比（gray-200）/ 交互元素 ≥44pt |

**四个最高频翻车点**（本技能自己总结）：① 删焦点环；② 只靠颜色传达状态；③ 动画阻塞输入 / 动 width-height；④ 表单只靠 placeholder 当 label。
