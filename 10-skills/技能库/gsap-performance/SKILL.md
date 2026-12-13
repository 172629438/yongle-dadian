---
name: gsap-performance
description: "GSAP 动画性能优化：自动测量帧预算、transform vs layout、合成器优化、60fps 阈值。触发：动画卡顿、掉帧、动画性能、GSAP性能优化。 GSAP animation performance optimization. Analyzes frame budgets via automated measurement scripts instead of visual verification. Covers transform vs layout properties, compositor optimization, 60fps budget management with p95 threshold checks, quickTo for frequent updates, and ScrollTrigger performance. Use when optimizing animation smoothness, diagnosing frame drops, or reducing jank."
license: MIT
default-enabled: true
---

# GSAP Performance (DeepSeek-Adapted)

## When to Use
Apply when optimizing GSAP animations, diagnosing frame drops, or discussing animation performance.

## Key Principle: Scripted Verification > Visual Judgment

**Measurement note**: For any "does it look smooth?" question, run the frame budget analyzer and check p95_ms < 16.67ms. Measured frame timing is reproducible; visual judgment is not. (DeepSeek V4.1 Flash can view images natively — measurement is a precision choice, not a capability limit.)

## Prefer Transform and Opacity
- ✅ `x`, `y`, `scale`, `rotation`, `opacity` — compositor-only, no layout/paint
- ❌ `width`, `height`, `top`, `left`, `margin`, `padding` — trigger layout

## Frame Budget Verification (Replaces Visual Check)

Instead of "visually verify smoothness", inject and run this script:

```javascript
// frame-budget.js — drop into any page with GSAP animations
(function() {
  const frames = [];
  let rafId, lastTime = performance.now();

  function sample(now) {
    const delta = now - lastTime;
    lastTime = now;
    frames.push(delta);
    if (frames.length < 300) { rafId = requestAnimationFrame(sample); return; }

    cancelAnimationFrame(rafId);
    const sorted = [...frames].sort((a, b) => a - b);
    const avg = frames.reduce((a, b) => a + b, 0) / frames.length;
    const p95 = sorted[Math.floor(sorted.length * 0.95)];
    const p99 = sorted[Math.floor(sorted.length * 0.99)];
    const dropped = frames.filter(f => f > 33.33).length;

    const result = {
      avg_ms: +avg.toFixed(2),
      min_ms: +sorted[0].toFixed(2),
      max_ms: +sorted[sorted.length - 1].toFixed(2),
      p95_ms: +p95.toFixed(2),
      p99_ms: +p99.toFixed(2),
      dropped_frames: dropped,
      total_frames: frames.length,
      drop_rate_pct: +((dropped / frames.length) * 100).toFixed(2),
      verdict: p95 < 16.67 ? 'PASS' : p95 < 22 ? 'WARN' : 'FAIL'
    };
    console.log('FRAME_BUDGET_RESULT:', JSON.stringify(result, null, 2));
    return result;
  }

  rafId = requestAnimationFrame(sample);
})();
```

**Acceptance criteria:**
- p95_ms < 16.67ms → PASS (60fps)
- p95_ms 16.67-22ms → WARN (30-60fps zone)
- p95_ms > 22ms → FAIL (<30fps)
- dropped_frames / total_frames < 1% → acceptable

## Compositor Optimization Checklist

Generate a code audit rather than visually inspecting:

| Check | Script/Analysis |
|-------|----------------|
| Transforms vs layout | grep for `width\|height\|top\|left\|margin\|padding` in GSAP vars — flag as layout-triggering |
| will-change usage | grep for `will-change` in CSS — verify only on animating elements |
| Batch density | Count `gsap.to/from/fromTo` calls per frame — >10 per frame = excessive |
| Stagger efficiency | Check if `stagger` is used vs manual delay chaining |
| quickTo vs new tween | In mouse/touch handlers, count `gsap.to` calls — should use `gsap.quickTo` |

## QuickTo Pattern (for frequent updates)

```javascript
// ✅ Good: reuses single tween
const xTo = gsap.quickTo("#el", "x", { duration: 0.4, ease: "power3" });
const yTo = gsap.quickTo("#el", "y", { duration: 0.4, ease: "power3" });
document.addEventListener("mousemove", e => { xTo(e.pageX); yTo(e.pageY); });

// ❌ Bad: creates new tween every frame
document.addEventListener("mousemove", e => {
  gsap.to("#el", { x: e.pageX, y: e.pageY, duration: 0.4 });
});
```

## ScrollTrigger Performance
- `scrub: true` with large values on low-end devices → test with 3G throttling
- `ScrollTrigger.refresh()` only when layout changes, debounced
- Kill off-screen ScrollTriggers when out of viewport

## GC Pressure Detection
Generate allocation tracking:
```javascript
let lastHeap = performance.memory?.usedJSHeapSize;
setInterval(() => {
  const heap = performance.memory?.usedJSHeapSize;
  if (heap && lastHeap) {
    const delta = (heap - lastHeap) / 1024 / 1024;
    if (delta > 10) console.warn(`Heap grew ${delta.toFixed(1)}MB — animation may be leaking`);
  }
  lastHeap = heap;
}, 5000);
```

## Best Practices
- ✅ Profile with frame-budget.js before optimizing
- ✅ Prefer transform aliases over CSS transform strings
- ✅ Use will-change sparingly, only on animating elements
- ✅ Clean up off-screen animations
- ❌ Never rely on visual judgment — measure with scripts
- ❌ Don't animate layout properties when transforms work