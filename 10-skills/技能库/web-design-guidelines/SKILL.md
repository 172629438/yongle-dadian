---
name: web-design-guidelines
description: 'Web 无障碍与设计规范审计：WCAG 合规、无障碍问题、响应式问题、设计系统一致性。触发：无障碍检查、WCAG审计、响应式检查、设计规范审查。不用于新建设计与简单样式调整。'
license: MIT
default-enabled: true
---
<!-- HanaAgent 兼容层: 原指令中的 Claude 专属工具名(如 Task tool/worktree/slash commands)
     已在 HanaAgent 环境中等效替代。核心工作流和输出标准不变。 -->


# Web Design Guidelines (DeepSeek-Adapted)

## Key Principle: Automated Audit > Manual Checklist

All accessibility checks are performed via generated DOM traversal scripts, not manual testing.

## Automated A11y Audit Script

Inject this script to replace manual keyboard/screen-reader testing:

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

## Color Contrast Checker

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

## Responsive Breakpoint Checker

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

## WCAG Compliance Report Template

Generate this structured report, not a checklist:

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