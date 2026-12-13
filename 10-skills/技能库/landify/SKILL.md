---
name: landify
description: >
  Generate a complete, single-file HTML landing page for any product, service, or physical store.
  Input: a URL / text description + optional module selection.
  Output: a white, clean, responsive landing page saved as .html on the user's desktop.
  Automatically detects industry type (SaaS/tech, food-beverage/store, content-media, education) and
  adapts module defaults, content strategy, and accent color accordingly.
  Trigger when the user asks to "make a landing page", "generate a landing page", "create a product page",
  "给产品做介绍页", "生成landing page", "做个价值介绍页", "做个店铺页", or provides a product/store link
  with instructions to turn it into a page.
---

# Landify — Landing Page Generator

Generate a single-file HTML landing page from any product, service, or store. Auto-detects industry type and adapts everything — module selection, content strategy, accent color, CTA design.

---

## Workflow

```
1. Parse input → extract product info, module selection
2. Detect industry type → load matching preset (Step 2)
3. Fetch content (if URL provided) → understand the product
4. Show product understanding summary → wait for confirmation or correction
5. Structure content by active modules
6. Generate HTML → save to ~/Desktop/{product-name}-landing.html
```

## Step 1: Parse Input

Extract from user message:
1. **Product source** — URL or text description
2. **Module selection** — explicitly listed modules, or use industry preset defaults
3. **Tone hints** — style preferences (e.g., "更 aggressive", "calm", "专业风", "可爱风")

Module override: user can specify in natural language regardless of industry defaults.
- "全开" = all modules on
- "不要对比表" = Compare off
- "需要案例和信任背书" = Case + Trust on

## Step 2: Industry Detection & Presets

After parsing input, classify into one industry type. Match based on keywords, context, and product description.

### Type A: SaaS / Tech Product

Keywords: app, 工具, 平台, SaaS, 软件, API, system, dashboard, automation, 效率, developer

**Module defaults**: Hero ✅, Pain ✅, Flow ✅, Feature ✅, CTA ✅ / Case ⬜, Compare ⬜, Trust ⬜

**Accent color**: `#2563eb` (blue)

**CTA style**: single primary button (trial/download/start)

**Content strategy**: problem-solution framework, feature-outcome focus, rational persuasion

### Type B: Food & Beverage / Physical Store

Keywords: 餐饮, 披萨, 咖啡, 奶茶, 餐厅, 店, 食物, 外卖, 人均, 菜单, 到店, 打卡

**Module defaults**: Hero ✅, Story ✅, Feature ✅, Trust ✅, CTA ✅ / Pain ⬜, Flow ⬜, Case ⬜, Compare ⬜

**Accent color**: `#ea580c` (warm orange) — or `#dc2626` (red) for spicy/heavy food, `#16a34a` (green) for health/salad

**CTA style**: multi-button — primary = navigate to store (地图导航), secondary = social follow (关注B站/小红书), tertiary = phone if available

**Content strategy**: brand story + emotional connection, social proof heavy, vibe/atmosphere focus

**Story module** (replaces Pain/Flow/Case):
- Tell the founding story or brand narrative
- If a unique origin story exists (e.g., "a VTuber opened this pizza shop"), lead with it
- Timeline format: 3–5 key milestones, each with date + title + 1–2 sentence description
- Highlight remarkable numbers (views, followers, growth) naturally within the narrative
- End by connecting the story to why the reader should visit/try

**Feature module** for F&B:
- Replace "feature list" with "why it's good" cards
- 4 items max: each = one compelling differentiator with short explanation
- Include price positioning (e.g., "低至10元") if available
- Focus on experience, not specifications

**Trust module** for F&B (ALWAYS ON):
- Platform data: follower count, rating score, review count
- Key endorsement: if a notable figure/account has featured this store, quote them
- User-generated content mentions: fan visits, check-in posts, vlogs (with view counts)
- NEVER fabricate reviews or ratings

**CTA module** for F&B:
- Must include: physical address, map link (高德/百度), phone number
- Social link if store has active social media (B站/小红书/抖音)
- Operating hours if available, or "关注动态获取最新营业时间"

### Type C: Content / Media / Creator

Keywords: 博主, up主, 播客, 频道, 课程, newsletter, 写作, 视频, 直播

**Module defaults**: Hero ✅, Feature ✅, Trust ✅, CTA ✅ / Pain ⬜, Flow ⬜, Case ✅, Compare ⬜

**Accent color**: `#7c3aed` (purple)

**CTA style**: follow/subscribe + latest content link

**Content strategy**: personality-driven, showcase best work, subscriber proof

### Type D: Education / Training

Keywords: 教育, 培训, 教材, 课程, 学校, 学习, 考试, 教练

**Module defaults**: Hero ✅, Pain ✅, Feature ✅, Compare ✅, CTA ✅ / Flow ⬜, Case ⬜, Trust ✅

**Accent color**: `#059669` (emerald)

**CTA style**: enroll/consultation + free trial

**Content strategy**: authority establishment, outcome demonstration, competitive differentiation

### Fallback
If industry type is unclear, use **Type A** defaults and generate. Don't ask the user to classify — make a judgment call.

## Step 3: Fetch & Understand

If a URL is provided:
- Use `web_fetch` to grab page content
- Extract: name, positioning, target audience, core value, features, pricing, social proof data
- If content is thin, supplement with `web_search`

If text description provided:
- Parse directly; clarify only if essential info is missing

**Output a brief product understanding summary before generating.** Include:
- Detected industry type
- Active modules (list them)
- Key facts extracted
- Anything uncertain or assumed

This lets the user correct misunderstandings before HTML generation.

## Step 4: Module Specifications

Module order is fixed. Disabled modules are skipped.

### Hero (always on)
- Name (large heading)
- One-line tagline (bold)
- Optional subtitle for context
- Max 5 lines total. Tight and punchy.

### Pain (Type A/D default)
- 2–4 pain points: bold title + paragraph each
- Agitate the cost of inaction
- End with pivot line ("you deserve better")

### Story (Type B default)
- See Type B preset above for full spec.

### Case (Type C default, others off)
- 2–3 scenarios: Before → After with numbers
- Max 3, each under 6 lines

### Flow (Type A default, others off)
- 3–5 steps, action verb + noun + one line
- First step must be trivially easy
- End with reassurance

### Feature (Type A/B/C/D default)
- 3–6 items, name + one-line explanation
- Focus on outcomes, not specifications
- For F&B: see Type B preset above

### Compare (Type D default, others off)
- Table: this product vs 2–3 alternatives
- 5–8 dimensions
- Highlight real strengths, never fabricate

### Trust (Type B/C/D default, Type A off)
- Platform data, ratings, follower counts
- Key endorsements / testimonials
- **If no real data exists, skip this module entirely. Never fabricate.**

### CTA (always on)
- Strong headline + action button(s)
- Optional: 2–3 FAQ items
- For F&B: see Type B preset above

## Step 5: HTML Generation

Save to `~/Desktop/{product-name}-landing.html`.

### Design System

```
Background:  #FFFFFF
Text:        #1a1a2e (primary), #666 (secondary)
Accent:      [per industry preset, see Step 2]
Light gray:  #f8f9fa (section alternation)
Border:      #e5e7eb
```

### Technical Requirements

- Single HTML file, all CSS in `<style>`, zero external dependencies
- Fully responsive (mobile-first, 768px breakpoint)
- Chinese-friendly: `font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif`
- Semantic HTML: `<header>`, `<main>`, `<section>`, `<footer>`
- Section max-width: 800px, centered
- Section padding: 80px vertical / 24px horizontal (mobile: 48px / 16px)
- Buttons: solid accent bg, white text, 8px radius, shadow on hover

### Style Rules

- White and clean. No background gradients. No decorative illustrations. No emojis in headings.
- Generous whitespace
- Section dividers: thin line or subtle bg shift
- Typography: h1 (2rem), h2 (1.5rem), h3 (1.25rem), body (1rem), small (0.875rem)
- Bullet points in accent color
- Tables: light gray header, alternating rows, clean borders

## Module Reference

For detailed module content patterns, templates, and examples, see [references/modules.md](references/modules.md).

For F&B-specific content strategy and patterns, see [references/fnb.md](references/fnb.md).
