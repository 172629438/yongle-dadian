---
name: gsap-advanced
description: "GSAP 高级：ScrollTrigger/pin/scrub/帧率优化/稀有插件。触发：ScrollTrigger/滚动动画/pin/scrub/帧率优化/动画掉帧/MorphSVG。基础走 gsap-core。"
license: MIT
default-enabled: true
---

# GSAP Advanced · 滚动动画与性能优化

## 触发边界
- ✅ 用本技能：ScrollTrigger 深度配置、帧预算分析、quickTo 优化、稀有插件
- ❌ 走 gsap-core：tween 基础、timeline、框架集成、常用插件

---

## 一、ScrollTrigger 深度滚动动画

### 注册
```javascript
gsap.registerPlugin(ScrollTrigger);
```

### 基础触发
```javascript
gsap.to(".box", { x: 500, duration: 1,
  scrollTrigger: { trigger: ".box", start: "top center", end: "bottom center", toggleActions: "play reverse play reverse" }
});
```

### 关键配置
- **trigger**: 定义 start/end 的元素
- **start/end**: 格式 `"triggerPos viewportPos"`，如 `"top center"`, `"bottom 80%"`
- **scrub**: Boolean 或秒数（平滑延迟）
- **toggleActions**: 四动作 onEnter / onLeave / onEnterBack / onLeaveBack
- **pin**: Boolean，固定触发元素
- **markers**: true 开发调试，生产移除

### Scrub（滚动驱动播放）
```javascript
gsap.to(".box", { x: 500,
  scrollTrigger: { trigger: ".box", start: "top center", end: "bottom center", scrub: true }
});
```

### Pin 固定
```javascript
scrollTrigger: { trigger: ".section", start: "top top", end: "+=1000", pin: true, scrub: 1 }
```

### Timeline + ScrollTrigger
```javascript
const tl = gsap.timeline({
  scrollTrigger: { trigger: ".container", start: "top top", end: "+=2000", scrub: 1, pin: true }
});
tl.to(".a", { x: 100 }).to(".b", { y: 50 });
```
> ⚠️ ScrollTrigger 放在 timeline 级别，不放子 tween 上

### 横向滚动（containerAnimation）
```javascript
gsap.to(scrollingEl, { xPercent: () => ... , ease: "none",
  scrollTrigger: { trigger: ... , pin: ... , start: "top top", end: "+=1000" }
});
```

### Refresh 与清理
- `ScrollTrigger.refresh()` — DOM/布局变化后重算位置
- `ScrollTrigger.getAll()` — 获取全部实例；`.kill()` 销毁
- 组件卸载时用 `gsap.context().revert()` 统一清理
- 离屏 ScrollTrigger 及时 kill

---

## 二、性能优化

### 核心原则：测量 > 目测
> 不要凭肉眼判断"顺不顺"。跑帧预算脚本，p95 < 16.67ms 才算 PASS。

### 帧预算分析脚本
```javascript
(function() {
  const frames = [];
  let rafId, lastTime = performance.now();
  function sample(now) {
    const delta = now - lastTime; lastTime = now;
    frames.push(delta);
    if (frames.length < 300) { rafId = requestAnimationFrame(sample); return; }
    cancelAnimationFrame(rafId);
    const sorted = [...frames].sort((a, b) => a - b);
    const p95 = sorted[Math.floor(sorted.length * 0.95)];
    const p99 = sorted[Math.floor(sorted.length * 0.99)];
    const dropped = frames.filter(f => f > 33.33).length;
    const result = {
      p95_ms: +p95.toFixed(2), p99_ms: +p99.toFixed(2),
      dropped_frames: dropped, total_frames: frames.length,
      verdict: p95 < 16.67 ? 'PASS' : p95 < 22 ? 'WARN' : 'FAIL'
    };
    console.log('FRAME_BUDGET:', JSON.stringify(result, null, 2));
  }
  rafId = requestAnimationFrame(sample);
})();
```
- p95 < 16.67ms → PASS（60fps）
- 16.67~22ms → WARN
- >22ms → FAIL（<30fps）

### Transform + Opacity（GPU 加速）
- ✅ `x, y, scale, rotation, opacity` — 纯合成器，不触发 layout/paint
- ❌ `width, height, top, left, margin, padding` — 触发 layout 重排

### quickTo（高频更新优化）
```javascript
// ✅ 复用单个 tween，鼠标跟随不卡顿
const xTo = gsap.quickTo("#el", "x", { duration: 0.4, ease: "power3" });
const yTo = gsap.quickTo("#el", "y", { duration: 0.4, ease: "power3" });
document.addEventListener("mousemove", e => { xTo(e.pageX); yTo(e.pageY); });

// ❌ 每帧创建新 tween → 内存泄漏 + 卡顿
```

### 合成器优化检查清单
| 检查项 | 方法 |
|--------|------|
| 是否动了 layout 属性 | grep `width\|height\|top\|left\|margin\|padding` |
| will-change 滥用 | 仅对实际动画元素设置 |
| tween 密度 | 每帧 >10 个 gsap.to 调用 = 过量 |
| stagger vs delay | 用 stagger 而非手动 delay 链 |
| 高频事件 | 用 quickTo 而非新建 tween |

### ScrollTrigger 性能
- `scrub: true` 大值在低端设备上测试 3G 节流
- `ScrollTrigger.refresh()` 仅在布局变化时调用，加 debounce
- 离屏 ScrollTrigger 及时 kill

### GC 压力检测
```javascript
let lastHeap = performance.memory?.usedJSHeapSize;
setInterval(() => {
  const heap = performance.memory?.usedJSHeapSize;
  if (heap && lastHeap && (heap - lastHeap) / 1048576 > 10)
    console.warn("Animation may be leaking memory");
  lastHeap = heap;
}, 5000);
```

---

## 三、稀有插件

### MorphSVG（SVG 形状变换）
```javascript
gsap.to("#diamond", { duration: 1, morphSVG: "#lightning" });
```

### DrawSVG（描边动画）
```javascript
gsap.from("#path", { duration: 1, drawSVG: 0 });
```

### CustomEase（自定义缓动曲线）
```javascript
const myEase = CustomEase.create("my-ease", ".17,.67,.83,.67");
gsap.to(".item", { x: 100, ease: myEase });
```

### Inertia（惯性拖拽） / Observer（事件观察） / ScrollSmoother（平滑滚动）
```javascript
Draggable.create(".box", { inertia: true });
Observer.create({ target: window, onUp: () => ... });
```

---

## 最佳实践

- ✅ 先跑 frame-budget.js 再优化——别猜
- ✅ Transform 别名 > CSS transform 字符串
- ✅ will-change 少用、只用在实际动画元素上
- ✅ 离屏动画及时清理
- ✅ ScrollTrigger 放 timeline 级别
- ❌ 不凭肉眼判断性能——用脚本测量
- ❌ 不在高频事件中创建新 tween——用 quickTo
- ❌ 不忘记 ScrollTrigger.refresh() + debounce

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
