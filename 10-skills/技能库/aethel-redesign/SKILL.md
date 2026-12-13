---
default-enabled: true
name: aethel-redesign
description: "前端UI设计与重设计，覆盖 landing page/dashboard/表单/设置页。触发：设计/重设计/前端UI/动画/排版/配色/review design。不用于：从零新建页面（走 frontend-design）；纯后端接口。"
user-invocable: true
argument-hint: "[craft|shape · audit|critique · animate|bolder|colorize|delight|layout|overdrive|quieter|typeset · adapt|clarify|distill · harden|onboard|optimize|polish · init|document|extract|live] [target]"
---


# Æthel Redesign — The Unified Frontend Skill

> **Æthel** (Old English, /ˈæ.θel/): noble, excellent, of distinguished quality.
> One skill. Three lineages. Zero AI slop.

## 血统溯源

本技能是以下三个 skills 的深度融合，非简单拼接：

| 源 Skill | 贡献精华 | 独一无二之处 |
|----------|---------|-------------|
| **frontend-design** (Anthropic) | 设计思考框架、大胆美学方向、差异化理念 | "用户会记住的一个点是什么" |
| **taste-skill** (Leonxlnx) | Brief 推断、三拨盘、设计系统地图、反默认纪律 | "先读 Brief，再动手" |
| **impeccable** (pbakaus) | 23 条命令、OKLCH 色彩、绝对禁令清单、AI slop test | 从 init 到 polish 的完整生命周期 |

冲突已解决：取最严格规则；保留各方独有贡献；消除冗余。

**2026-10 增补**：反 AI 味合并清单（Anthropic/Meta/OpenAI 三方 40+ 条 + 五域速查 + 交付终检）见 `aesthetic-core` 技能与 `design-systems\opus55\机制档案\07-反AI味总清单.md`——本技能 0.D 反默认纪律与其同源，交付前终检走 07 全表。

---

## 0. READ THE ROOM（先读 Brief，再动手）

### 0.A 读取信号

1. **页面类型** — landing（SaaS / 消费品 / 广告公司 / 活动）、portfolio（开发者 / 设计师 / 创意工作室）、redesign（保留 vs 翻新）、editorial / blog、dashboard、产品 UI
2. **用户用词** — "极简"、"安静"、"Linear 风"、"Awwwards"、"粗野主义"、"高端消费品"、"Apple 风"、"玩趣"、"严肃 B2B"、"杂志风"、"玻璃态"、"暗黑科技"
3. **参考信号** — 用户给的链接、截图、提到的产品名、竞品品牌
4. **受众** — 受众选审美，不是你的品味选审美
5. **已有品牌资产** — logo、品牌色、字体、摄影
6. **隐性约束** — 无障碍优先、公共部门、受监管行业、儿童产品 → 覆盖审美偏好

### 0.B 输出一行 Design Read（编码前必做）

```text
Reading this as: <页面类型> for <受众>, with a <风格> language,
leaning toward <设计系统 or 美学家族>.
```

### 0.C 三拨盘（Core Configuration）

| 拨盘 | 范围 | 含义 |
|------|------|------|
| `DESIGN_VARIANCE` | 1–10 | 1 = 完美对称，10 = 艺术性混沌 |
| `MOTION_INTENSITY` | 1–10 | 1 = 静态，10 = 电影级/物理 |
| `VISUAL_DENSITY` | 1–10 | 1 = 美术馆/通透，10 = 驾驶舱/密数据 |

**基线：8 / 6 / 4。**

| 信号 | VARIANCE | MOTION | DENSITY |
|------|:---:|:---:|:---:|
| minimalist / calm / editorial / Linear-style | 5–6 | 3–4 | 2–3 |
| premium consumer / Apple-y / luxury | 7–8 | 5–7 | 3–4 |
| playful / wild / Dribbble / Awwwards / agency | 9–10 | 8–10 | 3–4 |
| landing page / portfolio（默认） | 7–9 | 6–8 | 3–5 |
| trust-first / public-sector / a11y-critical | 3–4 | 2–3 | 4–5 |
| dashboard / 产品 UI / admin | 3–5 | 2–4 | 6–9 |
| redesign - preserve | =现有 | +1 | =现有 |
| redesign - overhaul | +2 | +2 | =现有 |

### 0.D 反默认纪律

AI 的默认行为是：紫色渐变 hero / 三个均等 feature card / 全局玻璃态 / 无限循环微动效 / Inter + slate-900。**上述全部禁止作为默认选择。**

---

## 1. DESIGN PHILOSOPHY（设计思考）

### 1.A 编码前的四个问题

1. **目的**：这个界面解决什么问题？谁用它？
2. **基调**：选一个极致方向并精确执行
3. **约束**：技术栈、性能、无障碍
4. **差异化**：什么让这个界面**令人难忘**？用户会记住的一个点是什么？

### 1.B 实现完整的可工作代码

不是原型，不是起点。可投入生产、功能完整、视觉引人注目、每个细节精心打磨。

---

## 2. DESIGN SYSTEM MAP（设计系统匹配）

### 2.A 何时使用真正的设计系统（用官方包）

| Brief reads as… | 使用 |
|----------------|------|
| Microsoft / enterprise SaaS / dashboards | `@fluentui/react-components` |
| Google-ish UI, Material-flavored | `@material/web` + Material 3 |
| IBM-style B2B / enterprise analytics | `@carbon/react` |
| GitHub-style devtool | `@primer/css` |
| UK public-sector service | `govuk-frontend` |
| US public-sector / trust-first | `uswds` |
| Modern accessible React | `@radix-ui/themes` |
| Modern SaaS / own components | `shadcn/ui` |
| Tailwind-based indie / small team | Tailwind v4 |

**诚实原则 + 一个项目一个系统。**

### 2.B 当 Brief 是美学方向而非系统

| 美学 | 诚实实现 |
|------|---------|
| Glassmorphism | `backdrop-filter` + 分层边框，纯色降级 |
| Bento | CSS Grid 混合单元格 |
| Brutalism | 原生 CSS、等宽、原始边框 |
| Editorial | 衬线、不对称网格、慷慨留白 |
| Dark tech | 等宽+霓虹点缀、终端 motif |
| Kinetic typography | CSS 动画、scroll-driven、GSAP |
| Apple Liquid Glass | 近似实现（backdrop-filter + 分层边框），标注为近似 |

---

## 3. COMMANDS（23 条命令）

#### Build
`craft [feature]` · `shape [feature]` · `init` · `document` · `extract [target]`

#### Evaluate
`critique [target]` — UX 设计审查 + 启发式评分
`audit [target]` — 技术质量检查（a11y、性能、响应式）

#### Refine
`polish [target]` · `bolder [target]` · `quieter [target]` · `distill [target]` · `harden [target]` · `onboard [target]`

#### Enhance
`animate [target]` · `colorize [target]` · `typeset [target]` · `layout [target]` · `delight [target]` · `overdrive [target]`

#### Fix
`clarify [target]` · `adapt [target]` · `optimize [target]`

#### Iterate
`live` — 浏览器中选中元素，生成替代方案

---

## 4. TYPOGRAPHY（字体排印）

### Sans 默认
- **Discouraged as default:** Inter, Roboto, Arial, system fonts
- **优先:** Geist, Outfit, Cabinet Grotesk, Satoshi

### Serif 纪律
- **Serif 极不鼓励作为默认。** Fraunces 和 Instrument_Serif 明确禁止
- Serif 仅在 Brief 明确写出版面名或真正 editorial/luxury 场景可用
- 斜体下行保护：含 y g j p q 时 `leading-[1.1]` 最小

### 规则
- Hierarchy via scale + weight contrast (≥1.25 ratio)
- Family count ≤ 3. One well-tuned family beats three competing
- Pair on contrast axis. No similar-but-not-identical pairings
- No all-caps body copy. No em-dashes
- `text-wrap: balance` on h1–h3; `pretty` on prose
- Hero heading: clamp() max ≤ 6rem, letter-spacing ≥ -0.04em

---

## 5. COLOR（色彩）

### 色彩策略
Restrained → Committed → Full palette → Drenched（动手前选）

### 规则
- Max 1 accent. Saturation < 80%. One palette per project. Color consistency lock
- Body ≥ 4.5:1, large text ≥ 3:1
- Use OKLCH. Tinted neutrals toward brand hue, not warmth-by-default

### 禁止的默认
- AI purple/blue glow gradient hero
- Premium beige+brass palette (#f5f1ea, #b08947 等家族)
- Cream/sand body bg (OKLCH warm-neutral band)
- Gray text on colored backgrounds

---

## 6. LAYOUT（空间构成）

- Vary spacing for rhythm. Cards are the lazy answer. Nested cards always wrong
- Flexbox 1D, Grid 2D. `repeat(auto-fit, minmax(280px, 1fr))`
- Semantic z-index scale. Never 999/9999
- NEVER `h-screen`. ALWAYS `min-h-[100dvh]`
- When VARIANCE > 4: avoid centered hero. Use split/asymmetric/pinned layouts
- One corner-radius scale per page
- No `w-[calc(33%-1rem)]`. Use Grid

---

## 7. MOTION（动效）

| INTENSITY | Behavior |
|:---:|---|
| ≥ 7 | GSAP ScrollTrigger, parallax, magnetic hover, text reveal |
| ≥ 5 | Staggered hero reveal, scroll entrances, hover scale |
| < 4 | Static. No scroll animations |

- Ease out exponential. No bounce/elastic
- Reduced motion mandatory: `@media (prefers-reduced-motion: reduce)`
- Staggering items legitimate. Uniform reflex is the tell
- Reveals must enhance already-visible default
- React: Motion library (`import { motion } from "motion/react"`)

---

## 8. INTERACTION（交互）

- Full cycle: Loading (skeleton) + Empty (beautiful) + Error (inline/toast) + Active (tactile -1px/0.98 scale)
- Button contrast WCAG AA. CTA never wraps at desktop. Ghost buttons need backdrop over photos
- Dropdowns: use dialog/popover API or portal to escape overflow:hidden clipping

---

## 9. ICONS

- Priority: Phosphor → Hugeicons → Radix → Tabler
- Discouraged: Lucide (only when explicitly asked)
- NEVER hand-roll SVGs. One family per project. Standardize strokeWidth
- No emojis as icons (override: only when user explicitly asks playful/social vibe)

---

## 10. COPY & LANGUAGE

- Every word earns its place. No restated headings
- No em dashes. No `--`. Use commas, colons, semicolons, periods
- No marketing buzzwords (streamline/empower/supercharge/leverage/unleash/transform/seamless/world-class/enterprise-grade/cutting-edge etc.)
- Button: verb+object. "Save changes" > "OK"
- Links need standalone meaning. "View pricing" > "Click here"
- No aphoristic cadence body copy

---

## 11. ABSOLUTE BANS（20 条绝对禁令）

1. Side-stripe borders (>1px colored accent on cards)
2. Gradient text (background-clip: text + gradient)
3. Glassmorphism as default
4. Hero-metric template (big number + small label + gradient)
5. Identical card grids (same size, icon+heading+text, repeated)
6. Tiny uppercase tracked eyebrow above every section
7. Numbered section markers as default (01·02·03)
8. Text overflow at any breakpoint
9. AI purple/blue gradient hero
10. Premium beige+brass palette as default
11. Cream/sand body bg (OKLCH warm-neutral)
12. Inter as default sans
13. Fraunces/Instrument_Serif as default serif
14. Bounce/elastic easing
15. Emojis as icons
16. Bare colorless defaults (solid white/gray, no atmosphere)
17. Nested cards
18. Pure-black drop shadows on light backgrounds
19. z-index: 999 or 9999
20. h-screen for hero sections

---

## 12. AI SLOP TEST

**一阶：** 从品类就能猜出主题+调色板 → 失败
**二阶：** 从品类+反引用猜出美学家族 → 失败
**终极：** 用户能记住的一个点是？不清晰 → 不够大胆

---

## 13. PRE-FLIGHT CHECKLIST

```
□ Typography: No Inter default. No serif default. No em-dashes
□ Color: No AI-purple. No premium-beige. One accent locked. Contrast passes
□ Layout: No centered hero when VARIANCE>4. No h-screen. Grid not flex-math
□ Icons: One family. No hand-rolled. No emojis
□ Motion: Matches INTENSITY dial. prefers-reduced-motion respected
□ Responsive: All breakpoints tested. No horizontal scroll. Touch ≥ 44px
□ Interaction: Loading+Empty+Error+Active states. Button contrast passes
□ Copy: No buzzwords. No em-dashes. Links standalone
□ Accessibility: Alt text. Focus states. Semantic HTML. Dark mode if promised
□ AI Slop: Two-tier test passed. One unforgettable element

---

## APPENDIX A: A11Y 无障碍审计脚本（吸收自 web-design-guidelines）

以下脚本可在浏览器 DevTools Console 中直接注入运行，替代人工键盘/屏幕阅读器测试。

### A.1 全量 A11y 审计（a11y-audit.js）

```javascript
// a11y-audit.js — full automated accessibility check
(function() {
  const violations = [];

  // Check 1: Interactive elements without accessible names
  document.querySelectorAll('button,a,input,select,textarea,[role]').forEach(el => {
    const name = (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') ||
                  el.title || el.textContent?.trim()?.slice(0, 50) || '');
    const isInteractive = ['BUTTON','A','INPUT','SELECT','TEXTAREA'].includes(el.tagName) ||
                          el.getAttribute('role');
    if (isInteractive && !name) {
      violations.push({type: 'MISSING_ACCESSIBLE_NAME', tag: el.tagName, id: el.id,
                       class: el.className?.slice(0, 50), text: el.textContent?.trim()?.slice(0, 30)});
    }
  });

  // Check 2: Images without alt text
  document.querySelectorAll('img:not([alt])').forEach(el => {
    const isDecorative = el.getAttribute('role') === 'presentation' || el.getAttribute('aria-hidden') === 'true';
    if (!isDecorative) {
      violations.push({type: 'MISSING_ALT_TEXT', src: el.src.split('/').pop(), id: el.id});
    }
  });

  // Check 3: Color-only status indicators (no icon, no text)
  document.querySelectorAll('[class*="status"],[class*="state"],[class*="indicator"],[class*="badge"]').forEach(el => {
    const hasIcon = el.querySelector('svg,i,span[class*="icon"],img');
    const hasText = el.textContent?.trim();
    if (!hasIcon && !hasText) {
      const style = getComputedStyle(el);
      violations.push({type: 'COLOR_ONLY_INDICATOR', tag: el.tagName, class: el.className,
                       bgColor: style.backgroundColor, color: style.color});
    }
  });

  // Check 4: Tab order gaps
  const focusable = Array.from(document.querySelectorAll(
    'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])'
  )).map(el => ({
    tag: el.tagName, id: el.id,
    tabindex: parseInt(el.getAttribute('tabindex') || '0'),
    label: (el.getAttribute('aria-label') || el.textContent?.trim()?.slice(0, 30) || '')
  }));

  const manualOrder = focusable.filter(f => f.tabindex > 0).sort((a, b) => a.tabindex - b.tabindex);
  for (let i = 1; i < manualOrder.length; i++) {
    if (manualOrder[i].tabindex - manualOrder[i-1].tabindex > 1) {
      violations.push({type: 'TABINDEX_GAP', from: manualOrder[i-1].tabindex, to: manualOrder[i].tabindex});
    }
  }

  // Check 5: Missing labels on form inputs
  document.querySelectorAll('input:not([type="hidden"]):not([type="submit"]):not([type="button"]),textarea,select').forEach(el => {
    const hasLabel = el.id && document.querySelector(`label[for="${el.id}"]`);
    const hasAriaLabel = el.getAttribute('aria-label');
    const hasAriaLabelledby = el.getAttribute('aria-labelledby');
    if (!hasLabel && !hasAriaLabel && !hasAriaLabelledby) {
      violations.push({type: 'MISSING_LABEL', tag: el.tagName, id: el.id, name: el.name, placeholder: el.placeholder});
    }
  });

  console.log('A11Y_AUDIT_RESULT:', JSON.stringify({
    violations: violations,
    count: violations.length,
    focus_order_count: focusable.length,
    verdict: violations.length === 0 ? 'PASS' : `${violations.length} violation(s) found`
  }, null, 2));
})();
```

### A.2 色彩对比度检查（contrast-check.js）

```javascript
// contrast-check.js — compute WCAG contrast ratios from CSS
function relativeLuminance(r, g, b) {
  const [rs, gs, bs] = [r, g, b].map(c => {
    c /= 255;
    return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * rs + 0.7152 * gs + 0.0722 * bs;
}

function contrastRatio(hex1, hex2) {
  const parse = h => [parseInt(h.slice(1,3),16), parseInt(h.slice(3,5),16), parseInt(h.slice(5,7),16)];
  const [r1,g1,b1] = parse(hex1); const [r2,g2,b2] = parse(hex2);
  const l1 = relativeLuminance(r1,g1,b1); const l2 = relativeLuminance(r2,g2,b2);
  const ratio = (Math.max(l1,l2) + 0.05) / (Math.min(l1,l2) + 0.05);
  const aa = ratio >= 4.5 ? 'PASS' : 'FAIL';
  const aaLarge = ratio >= 3 ? 'PASS' : 'FAIL';
  return {ratio: +ratio.toFixed(2), AA_normal: aa, AA_large: aaLarge};
}

// Usage: contrastRatio('#2C2416', '#F0EDE6')
```

### A.3 响应式断点检查（responsive-check.js）

```javascript
// responsive-check.js
const breakpoints = [320, 480, 768, 1024, 1280, 1440, 1920];
const results = [];
const originalWidth = window.innerWidth;

function testBreakpoint(width) {
  window.resizeTo(width, window.innerHeight);
  setTimeout(() => {
    const overflowX = document.documentElement.scrollWidth - window.innerWidth;
    const overflowY = document.documentElement.scrollHeight - window.innerHeight;
    const hasHorizontalScroll = overflowX > 5;
    results.push({width, overflowX, hasHorizontalScroll, viewportHeight: window.innerHeight});
    const next = breakpoints[breakpoints.indexOf(width) + 1];
    if (next) testBreakpoint(next);
    else {
      window.resizeTo(originalWidth, window.innerHeight);
      console.log('RESPONSIVE_RESULT:', JSON.stringify(results));
    }
  }, 300);
}
testBreakpoint(breakpoints[0]);
```

### A.4 WCAG 合规报告模板

```yaml
wcag_audit:
  perceivable:
    color_contrast: {pass_count, fail_count, violations: [...]}
    text_alternatives: {images_without_alt: [...], pass: bool}
    adaptable: {zoom_200pct: pass/fail, horizontal_scroll_at_200pct: bool}
  operable:
    keyboard_accessible: {tab_order_gaps: [...], focus_traps: [...], skip_links_present: bool}
    enough_time: {auto_play_media: [...], timeouts_announced: bool}
  understandable:
    readable: {lang_attribute_present: bool, reading_level_estimate: str}
    predictable: {consistent_nav: bool, consistent_identification: bool}
  robust:
    compatible: {aria_usage_count, invalid_aria: [...], duplicate_ids: [...]}
  overall_score: {pass_rate: pct, level: 'AA'|'AAA', recommendation: str}
```
```

## 程序化验证脚本（并入自 frontend-design）

纯文本模型无法"看"渲染结果，用脚本度量替代视觉判断。三个脚本位于 `scripts/`（浏览器控制台执行）：

| 脚本 | 用途 | 执行方式 |
|---|---|---|
| `layout-validator.js` | 溢出/重叠/边距/容器检查，输出 violations 报告 | 页面打开后控制台粘贴 |
| `responsive-validator.js` | 断点矩阵（320-1440px）逐档 iframe 测试 | 同上 |
| `design-token-extractor.js` | 提取 CSS 变量（colors/spacings/fonts/radii）供量化分析 | 同上 |

执行结果以 JSON 形式返回，把 violations 逐条对照修复后再跑一遍。

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/aethel-redesign/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

## 本机补充（2026-10-18 自旧版并入）

---
default-enabled: true
name: aethel-redesign
description: "前端UI设计与重设计，覆盖 landing page/dashboard/表单/设置页。触发：设计/重设计/前端UI/动画/排版/配色/review design。"
user-invocable: true
argument-hint: "[craft|shape · audit|critique · animate|bolder|colorize|delight|layout|overdrive|quieter|typeset · adapt|clarify|distill · harden|onboard|optimize|polish · init|document|extract|live] [target]"
---
