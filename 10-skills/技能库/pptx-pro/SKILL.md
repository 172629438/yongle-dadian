---
name: pptx-pro
description: "从零做 PPT + 美化 + 读取/编辑/转换 + 结构分析。Triggers: 做PPT/McKinsey PPT/美化PPT/PPT排版/PPT结构分析/make slides。NOT for 逐页视觉评审打分→ds-vision。"
contract:
  inputs:
    - { name: content-outline, type: spec, required: true, desc: "内容大纲/原始文稿" }
  outputs:
    - { name: presentation, type: slide-deck, desc: "PowerPoint 演示文稿" }
  provides: [presentation-creation, slide-design]
license: MIT
default-enabled: true
---

# PPTX Pro · Complete Presentation Suite

> **交付前必跑（2026-10-22 修订为四件套）**：① 一键闸门 `python %HANAKO%\tools\pptx_gate.py <pptx> --tol-mil 20`（硬项不过退出码 1，**不得交付**）；② 几何解剖 `python %HANAKO%\tools\pptx_deep_dump.py <pptx> <outdir>`（逐页越界 / 溢出 / 重叠）；③ 渲染回读 `python %HANAKO%\tools\pptx_align_check.py <pptx> --render <outdir>`，图交 `ds-vision` 看；④ 量化回执填 `aesthetic-core\references\design-receipt.md`。门的顺序与失败处理见 `skills\deck-suite\references\delivery-gates.md`（**唯一事实源**），本文与 `%HANAKO%\docs\ppt-layout-closed-loop.md` 只引不另写。

## 三大工作流

### Workflow 1: 从头创建

```
内容收集 → 选择布局(70种模式) → 套用McKinsey设计系统 → 代码生成 → 结构验证
```

### Workflow 2: 美化现有 PPT (12点诊断)

#### 诊断引擎
1. 网格对齐 / 2. 间距一致性 / 3. 字体混乱 / 4. 字号不一致 / 5. 边距违规
6. 文本溢出 / 7. 元素重叠 / 8. 颜色>5种 / 9. 内容密度 / 10. 标题一致性
11. 孤立元素 / 12. 项目符号混乱

#### 自动修复
对齐吸附、字体规范化、重叠微移、套用设计系统

### Workflow 3: 读写与转换

```bash
python -m markitdown file.pptx  # 提取文本
```

转 PDF / 逐页 PNG 预览：**本机无 soffice**，走 WPS COM——
`python %HANAKO%\skills\pptx-native-pipeline\preview.py <file.pptx> <outdir>`
（已内置 WPS 回退，2026-09-26 实测可用；渲染铁律见 `%HANAKO%\design-systems\隆基设计资产索引.md` §五）。

---

## McKinsey Design System

### Color

| Name | Hex | Usage |
|------|-----|-------|
| NAVY | #051C2C | Primary, titles, cover |
| DARK_GRAY | #333333 | Body text |
| MED_GRAY | #666666 | Secondary text, labels |
| LINE_GRAY | #CCCCCC | Separators, table rows |
| BG_GRAY | #F2F2F2 | Background panels |
| WHITE | #FFFFFF | Background, text on dark |
| BLACK | #000000 | Lines |
| ACCENT_BLUE | #006BA6 | Card 1 |
| ACCENT_GREEN | #007A53 | Card 2 |
| ACCENT_ORANGE | #D46A00 | Card 3 |
| ACCENT_RED | #C62828 | Card 4 / warning |

### Typography

| Size | Use | Font |
|------|-----|------|
| 44pt | Cover title | Georgia / KaiTi |
| 28pt | Section header | Georgia / KaiTi |
| 22pt | Action title (bold, full sentence) | Georgia / KaiTi |
| 18pt | Sub-header | Arial |
| 14pt | Body | Arial |
| 9pt | Footnote | Arial |

Body text always left-aligned. NO other sizes. Chinese: KaiTi for headers.

### Design Philosophy

- Extreme minimalism: no shadows, 3D, gradients, decorative elements
- Flat design: solid colors only, rectangles for lines (never connectors)
- Consistency: unified palette, strict font hierarchy

---

## 9 Production Guard Rails

| # | Rule | Method |
|---|------|--------|
| 1 | 内容与底栏间距 ≥0.15" | 程序化测量 |
| 2 | 右边界 ≤12.533"，底部 ≤6.95" | 溢出保护 |
| 3 | 底部留白 ≤0.3" | 自动调整 |
| 4 | 图例颜色 = 图表颜色 | 色块验证 |
| 5 | 标题统一 add_action_title() | 样式检查 |
| 6 | 坐标轴标签居中于网格跨度 | 位置计算 |
| 7 | ≥8页 PPT 至少 1 个图片占位 | 内容审计 |
| 8 | item_w = (CW - gap*(n-1))/n | 数学计算 |
| 9 | BLOCK_ARC 用于圆形图表 | 形状类型检查 |

---

## v1.1 新增: 内容质量六维门

*源自零碳园区 PPT 审查实战——视觉层面的 12 点诊断保证"好看"，六维门保证"可信"。*

### 为什么需要内容质量门

12 点诊断 + 9 条防护栏覆盖的是视觉和排版层面。但 AI 生成的 PPT 最致命的问题不在排版——在于**数据是编的、定位是模糊的、关键数字是占位符**。六维门在 PPT 生成后/交付前强制执行。

### 六维检查清单

| 维度 | 检查项 | 红灯信号 | 修复方式 |
|------|--------|---------|---------|
| **数据可信度** | 政策文号/数字/日期是否真实可查 | 编造文号、无来源、"预计"当"事实" | 逐一标注来源，不确定的写"待核实" |
| **差异化定位** | 方案有没有明确的记忆点 | 多方向并列、模板感重 | 从 4 个定位中选 1 个（最低成本/最快见效/最前沿/政策最大化） |
| **占位符清零** | 关键数据是否还是 XX | "XX亿元"、空白表格 | 跑 `tools\pptx_placeholder_scan.py <deck>`（FAIL 级必须清零），再人工过一遍 |
| **信息图质量** | 图是装饰还是支撑理解 | 只有图标/背景图 | 补数据图/架构图/实景照，至少 3 张 |
| **信息密度** | 单页是否过载 | >8 行文字或 >5 个数据点 | 拆页或精简 |
| **亮点保留** | 最有说服力的部分是否在 | 反向思维/反面教材被删 | 固定保护，不参与优化裁剪 |

### 使用方式

```
PPT 生成完成后:
1. 占位符清零 —— 先跑脚本，机械清掉可判定的：
   python C:\Users\LENOVO\.hanako\tools\pptx_placeholder_scan.py <deck.pptx>
   退出码 1 = 有 FAIL 级占位符，不可交付（--json 给机器读，--lenient 只看 FAIL 级）
2. 逐页过其余五维（人工判断）
3. 每个红灯 → 标注页码 + 修正方向
4. 输出: 修订清单（用于发给 AI 或人工修改）
```

### 与其他模块的关系

```
12点视觉诊断 (已有) → 排版/字体/颜色/对齐
9条防护栏 (已有)   → 间距/溢出/图表规范
六维内容门 (v1.1)  → 数据/定位/视觉/密度/亮点
                   ↓
             只有三门全过，才能交付
```

---

## Core Code Patterns

### Action Title + Separator
```python
def add_action_title(slide, text):
    add_text(slide, Inches(0.8), Inches(0.15), Inches(11.7), Inches(0.9), text,
             font_size=Pt(22), font_color=BLACK, bold=True, font_name='Georgia',
             anchor=MSO_ANCHOR.BOTTOM)
    add_hline(slide, Inches(0.8), Inches(1.05), Inches(11.7), BLACK, Pt(0.5))

def add_hline(slide, x, y, length, color=BLACK, thickness=Pt(0.5)):
    return add_rect(slide, x, y, length, max(int(thickness), Emu(6350)), color)
```

### Anti-Corruption Pattern
```python
def _clean_shape(shape):
    sp = shape._element
    style = sp.find(qn('p:style'))
    if style is not None: sp.remove(style)
```
Always call after `add_shape()`. After `prs.save()`, run `full_cleanup()` to sanitize theme XML.

### BLOCK_ARC for Circular Charts
```python
from pptx.enum.shapes import MSO_SHAPE
sh = slide.shapes.add_shape(MSO_SHAPE.BLOCK_ARC, left, top, width, height)
# adj1=start_angle, adj2=end_angle, adj3=inner_radius_ratio
# Angles in 60000ths of degree, CW from 12 o'clock
```
Each segment = 1 shape. Use for donut/pie/gauge charts.

---

## Layout → Content Type Mapping

| Content Type | Layout |
|-------------|--------|
| 关键数字 | Big Number — 44pt stat + 14pt label |
| 2选项对比 | Side-by-Side columns, equal width, accent top borders |
| 3-4并列概念 | 3-Pillar or 4-Column grid with accent circle labels |
| 流程/步骤 (3-6) | Horizontal chevron flow |
| 时间线 (4-8) | Horizontal timeline with phase indicators |
| 数据表 (>5行) | Table with NAVY header + LINE_GRAY row separators |
| 时序+数值 | Bar, Line, or Stacked Area chart |
| 类别对比 | Horizontal Bar Chart |
| 占比分析 | Donut or Pie (BLOCK_ARC) |
| 内容+图片 | Left/Right Content+Image placeholder |
| 风险矩阵 | 2x2 Grid with axis labels |
| 战略建议 | Numbered List with colored panel cards |
| 高管看板 | KPI cards + chart grid |

### Content Density Rules

- ≥3 visual blocks per slide. Body area utilization ≥50%
- Action titles = FULL SENTENCES with key insight
- Source attribution on every content slide
- When data has dates + values → USE chart. Never text-only for numerical data.

### Recommended Structure

10-12 slides: Cover → TOC → Exec Summary → 4-5 Supporting Arguments → 2-3 Case Studies → Synthesis → Closing. Min 8 slides. TOC must list ALL sections. Vary layout on consecutive slides.

---

## 职责边界

本 skill 已吸收:
- ~~mck-ppt-design~~ — 核心代码模式 + 防护栏实现
- ~~pptx~~ — python-pptx API + 10色板 + 自动QA
- ~~pptx-structure~~ — 母版/版式/主题结构分析

品牌模板复刻 → brand-pptx skill。

---

## 融合模块 · 10色板 + 5幻灯片类型 (absorbed: pptx)

预设色板: Azure Blue / Forest Green / Warm Red / Deep Purple / Ocean Teal / Sunset Orange / Slate Grey / Golden Amber / Rose Pink / Midnight Navy

幻灯片类型: Title Slide / Content Slide / Two-Column / Image-Heavy / Data Dashboard

自动QA检查: 文本溢出、元素重叠、对比度不足、字体一致性

---

## 融合模块 · 结构分析 (absorbed: pptx-structure)

### 模板分析
- 统计母版数量、版式种类、每种版式的占位符类型
- 识别主题字体、配色方案、默认间距
- 检测模板中残留的占位文本和示例内容

### 幻灯片结构审计
- 每张幻灯片使用的版式
- 实际内容与占位符的匹配度
- 文本框溢出、对齐问题、对比度
- 注释、备注、图表数据完整性

### 内容-版式匹配
- 内容数量与占位符数量匹配
- 图表数据维度与图表类型兼容性
- 图片与占位符尺寸适配

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/pptx-pro/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

## 模板复刻与数轴校准（2026-10-19 从 `pptx-native-pipeline` 搬入，原技能已退役）

### 主题双抽（重要洞察）

**很多真实主题色不在 `theme1.xml`，而在形状填充里**（如隆基红 `C00000` 就是形状填充）。所以必须两路都跑：`theme_extract`（抽形状填充得品牌色）+ `template_analyze`（抽 theme1/母版/版式/每页背景/组件），**以形状色素为准**。绘制器只吃 token，不自己发明颜色。

### 数轴图五步

```
1 抽     theme_extract.py 源.pptx -> design-token.json
         template_analyze.py 源.pptx -> template_profile.json
2 生     dual_version.py 数据.json -> *_eu.json / *_cn.json（量程自动含成本线）
         painter.py *_cn.json out.pptx（吃 token，点位严格落轴）
3 审     audit.py out.pptx（越界/溢出/重叠/值↔轴一致）
4 预     preview.py out.pptx outdir（本机无 soffice，已内置 WPS COM 回退）
5 正     corrector.py 源.pptx axis_spec.json out.pptx（只在原文件挪点位，不动颜色）
```

### 模板保真的四维对照（逐页 vs 所选源页）

把源页当作**关系型视觉契约**，保留语义地标而非图元数量：
1. **整体轮廓与分组**：主要区域、分栏、阅读顺序仍可辨认。
2. **首读层级**：标题、主图/表、支撑说明的相对视觉重量不变。
3. **颜色关系**：模板强调区与深色填充的**反色文本极性**保持（深底用浅字、浅底用正文色/柔色）。
4. **内容适配**：新内容在继承构图里读得顺，不挤、不孤标、不靠装饰填充。

某一维不合理 → 改现有意义区或**另选源页**，不硬塞。空白 Box、重复装饰、图元数量不计入保真度。

### 设计库（可生长）

每验收一套好模板，把它的 `design-token.json`（色板/字体/间距/版式类型）+ 背景/组件清点存进 `design_lib/`；新任务从库里挑最贴近的 token。**库越大，好看越稳**——是持续积累，不是一次性预训练。

### 交付前三道体检

越界/溢出/重叠/对比度 → `layout_validator.py`；对齐漂移 → `pptx_align_check.py`；字体依赖 → `pptx_font_check.py`；最后必须 `preview` 亲眼看一次（坐标对不等于看着对）。

## 参数层与门禁（2026-10-20 建）

- **取值**：字号阶梯 / 色板配比 / 留白 / 间距一律从 `..\aesthetic-core\references\design-numbers.md` 取（PPT 栏）；隆基材料改取 `..\longi-visual-system`。
- **门禁**：生成后用 `python tools\deck_lint.py <pptx>` 查字号底线、标题比例、字体可信度、色数、结构覆盖率、页型重复。
- **判断类**：交付前过 `..\aesthetic-core\references\delivery-checklist.md` §B 12 条。
