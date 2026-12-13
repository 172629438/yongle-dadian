---

name: frontend-design
description: "生产级前端界面设计（有辨识度的视觉质量），DeepSeek 适配：用 computed style 做布局验证。触发：完整网页、web pages、landing pages、落地页、SaaS 页面、深色科技风页面、带动效的页面、Dashboard、任何需要精致视觉的前端界面。不用于后端逻辑、简单 HTML 片段、移动端 App（本机不涉移动开发）。英文触发：web pages, landing pages, dashboards, mobile apps。"
license: MIT
default-enabled: true
---

# Frontend Design (DeepSeek-Adapted)

## Key Principle: Structural Validation > Visual Preview

Validate layout quality through programmatic DOM/CSS analysis rather than eyeballing. Rationale: measured geometry is reproducible and locatable to a specific element, while visual judgment is neither. (DeepSeek V4.1 Flash sees images natively — this is a precision choice, not a capability limit.)

## Layout Validation Script

Generate this to verify layout correctness without visual inspection:

```javascript
// layout-validator.js
(function() {
  const report = { elements: [], violations: [] };
  const viewport = { w: window.innerWidth, h: window.innerHeight };

  // Extract all major layout elements
  document.querySelectorAll('header,main,footer,nav,aside,section,article,div[class*="container"],div[class*="wrapper"]').forEach(el => {
    const rect = el.getBoundingClientRect();
    const style = getComputedStyle(el);
    report.elements.push({
      tag: el.tagName,
      class: el.className?.slice(0, 50),
      rect: { x: +rect.x.toFixed(1), y: +rect.y.toFixed(1), w: +rect.width.toFixed(1), h: +rect.height.toFixed(1) },
      display: style.display, position: style.position,
      overflow: style.overflow, zIndex: style.zIndex
    });

    // Overflow detection
    if (rect.width > viewport.w + 10) violations.push({type:'HORIZONTAL_OVERFLOW', element: el.className, width: rect.width, viewport: viewport.w});
    if (rect.right > viewport.w && style.position !== 'fixed') violations.push({type:'OFFSCREEN_RIGHT', element: el.className});
    if (rect.left < -10) violations.push({type:'OFFSCREEN_LEFT', element: el.className});
  });

  // CSS Variable consistency check
  const usedVars = new Set();
  document.querySelectorAll('*').forEach(el => {
    const style = getComputedStyle(el);
    for (let i = 0; i < style.length; i++) {
      const val = style.getPropertyValue(style[i]);
      const matches = val.match(/var\(--[\w-]+\)/g);
      if (matches) matches.forEach(m => usedVars.add(m));
    }
  });

  const declaredVars = new Set();
  for (const sheet of document.styleSheets) {
    try {
      for (const rule of sheet.cssRules) {
        if (rule.style) {
          for (let i = 0; i < rule.style.length; i++) {
            if (rule.style[i].startsWith('--')) declaredVars.add('--' + rule.style[i]);
          }
        }
      }
    } catch(e) {} // cross-origin stylesheet
  }

  const missingVars = [...usedVars].filter(v => !declaredVars.has(v.replace('var(','').replace(')','')));

  report.css_variables = {
    declared: declaredVars.size,
    used: usedVars.size,
    missing: missingVars,
    consistency_score: declaredVars.size > 0 ? (1 - missingVars.length / usedVars.size) * 100 : 100
  };

  // Spacing consistency
  const margins = new Set(), paddings = new Set();
  document.querySelectorAll('*').forEach(el => {
    const s = getComputedStyle(el);
    margins.add(s.marginTop); margins.add(s.marginBottom);
    paddings.add(s.paddingTop); paddings.add(s.paddingBottom);
  });
  report.spacing = {
    unique_margins: [...margins].filter(m => m !== '0px').length,
    unique_paddings: [...paddings].filter(p => p !== '0px').length,
    score: [...margins, ...paddings].filter(v => v !== '0px').length <= 8 ? 'GOOD' : 'TOO_MANY_UNIQUE_VALUES'
  };

  console.log('LAYOUT_REPORT:', JSON.stringify({ violations, element_count: report.elements.length, ...report }, null, 2));
})();
```

## Responsive Breakpoint Validation

```javascript
// responsive-validator.js
const breakpoints = [320, 480, 768, 1024, 1280, 1440];
const results = [];
let idx = 0;

function test(w) {
  const iframe = document.createElement('iframe');
  iframe.style.cssText = `position:fixed;top:0;left:0;width:${w}px;height:100vh;border:none;z-index:99999`;
  iframe.src = window.location.href;
  document.body.appendChild(iframe);

  iframe.onload = () => {
    const doc = iframe.contentDocument;
    const overflowX = doc.documentElement.scrollWidth - w;
    const hasHorizontalScroll = overflowX > 5;
    const elementsOutside = Array.from(doc.querySelectorAll('*')).filter(el => {
      const r = el.getBoundingClientRect();
      return r.right > w + 10 || r.left < -10;
    }).length;

    results.push({ width: w, overflowX, hasHorizontalScroll, elementsOutsideViewport: elementsOutside });
    document.body.removeChild(iframe);

    idx++;
    if (idx < breakpoints.length) test(breakpoints[idx]);
    else console.log('RESPONSIVE_REPORT:', JSON.stringify({ breakpoints: results, all_pass: results.every(r => !r.hasHorizontalScroll) }));
  };
}
test(breakpoints[0]);
```

## Component Quality Gates (Automated)

Instead of "does it look good?", check:

| Gate | Check | Script |
|------|-------|--------|
| No overflow | All elements fit within viewport at all breakpoints | responsive-validator.js |
| Consistent spacing | ≤8 unique margin/padding values | layout-validator.js |
| CSS variable hygiene | No undeclared CSS variables | layout-validator.js (css_variables check) |
| Z-index sanity | No z-index > 100 or negative values in layout | layout-validator.js |
| Color consistency | All colors from CSS variables, not hardcoded | grep for `#[0-9a-fA-F]` in components |

## Design Token Extraction

```javascript
// Extract all design tokens from CSS for computable analysis
(function() {
  const tokens = { colors: new Set(), spacings: new Set(), fonts: new Set(), radii: new Set() };
  for (const sheet of document.styleSheets) {
    try {
      for (const rule of sheet.cssRules) {
        if (rule.style) {
          for (let i = 0; i < rule.style.length; i++) {
            const prop = rule.style[i];
            const val = rule.style.getPropertyValue(prop);
            if (prop.startsWith('--color')) tokens.colors.add(val);
            if (prop.startsWith('--spacing')) tokens.spacings.add(val);
            if (prop.startsWith('--font')) tokens.fonts.add(val);
            if (prop.startsWith('--radius')) tokens.radii.add(val);
          }
        }
      }
    } catch(e) {}
  }
  console.log('DESIGN_TOKENS:', JSON.stringify({
    color_count: tokens.colors.size,
    spacing_count: tokens.spacings.size,
    font_count: tokens.fonts.size,
    radius_count: tokens.radii.size,
    verdict: tokens.colors.size >= 3 && tokens.spacings.size >= 4 ? 'WELL_TOKENIZED' : 'NEEDS_MORE_TOKENS'
  }));
})();
```