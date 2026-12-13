---

name: gsap-core
description: 'GSAP 完整动画引擎：gsap.to/from/fromTo、easing、stagger、timeline 编排、React/Vue/Svelte/Nuxt 集成、ScrollTo/Flip/Draggable/SplitText 插件、gsap.utils。高级 ScrollTrigger 走 gsap-advanced。'
license: MIT
default-enabled: true
---

# GSAP Core · 动画基础引擎

## 触发边界
- ✅ 用本技能：tween 基础、timeline 编排、框架集成、常用插件
- ❌ 走 gsap-advanced：ScrollTrigger 深度配置、帧预算分析、性能诊断、稀有插件（MorphSVG/CustomEase）

---

## 〇、动效审美纪律（写第一行动画前先过）

> 完整版：`aesthetic-core` 技能；本节为其动效域速查。GSAP 是技术引擎，这些是"什么值得动"的纪律。

- **语义分离**：spatial（位移/形变/旋转）可有轻微回弹；**effects（颜色/透明度）绝不过冲**（把 back.out 用在 opacity 上是典型失误）
- **时长守面积律**：小元素 0.2–0.3s、大区域 0.4–0.6s；进慢出快（进场可长、退场要快）
- **单一编排时刻 > 分散效果**：一个编排好的入场序列优于全页 hover/fade 铺满（"fade-up on everything 是一眼 AI"）
- **高频交互不加动效**（按钮 hover 微变可以有；"每次交互都要等动画"不行）
- **`prefers-reduced-motion` 必须降级**（本技能已有 matchMedia 示例——保持为硬要求）
- **避免持续振荡**（~0.2Hz 是感官禁区）；装饰性动效不做（unnatural/distracting/decorative 三罪状）
- 系统级过渡（页面/路由/列表刷新）守克制纪律；镜头内部表演才允许风格化抽帧

## 一、核心 Tween

```javascript
gsap.to(targets, vars)      // 当前 → vars
gsap.from(targets, vars)    // vars → 当前
gsap.fromTo(targets, fromVars, toVars)  // 显式起止
gsap.set(targets, vars)     // 立即生效（duration=0）
```

### 常用 vars
- **duration**: 秒（默认 0.5）
- **delay**: 延迟秒数
- **ease**: `"power1.out"`, `"power3.inOut"`, `"back.out(1.7)"`, `"none"`
- **stagger**: 数值（秒间隔）或 `{ amount: 0.3, from: "center" }`
- **repeat**: 次数或 `-1` 无限
- **yoyo**: boolean，配合 repeat 往返

### Transform 别名（优先使用）
`x, y, z, xPercent, yPercent, scale, scaleX, scaleY, rotation, rotationX, rotationY, skewX, skewY, transformOrigin, autoAlpha`

### 函数式参数
```javascript
gsap.to(".item", { x: (i) => i * 50, stagger: 0.1 });
```

### 全局默认值
```javascript
gsap.defaults({ duration: 0.6, ease: "power2.out" });
```

### 响应式 + 减少动效
```javascript
const mm = gsap.matchMedia();
mm.add("(min-width: 800px)", () => { gsap.to(...); });
mm.add({ isDesktop: "(min-width: 800px)", reduceMotion: "(prefers-reduced-motion: reduce)" }, (ctx) => {
  gsap.to(".box", { rotation: ctx.conditions.isDesktop ? 360 : 180, duration: ctx.conditions.reduceMotion ? 0 : 2 });
});
```

---

## 二、Timeline 编排

### 创建与链式调用
```javascript
const tl = gsap.timeline();
tl.to(".a", { x: 100, duration: 1 })
  .to(".b", { y: 50, duration: 0.5 })
  .to(".c", { opacity: 0, duration: 0.3 });
```

### Position Parameter（精确时序控制）
- **绝对**: `1` — 从 1 秒开始
- **相对**: `"+=0.5"` — 上一步结束后 0.5s；`"-=0.2"` — 提前 0.2s
- **Label**: `"labelName"`, `"labelName+=0.3"`
- **对齐**: `"<"` — 与上一步同时开始；`">"` — 上一步结束时开始

### Labels 与播放控制
```javascript
tl.addLabel("intro", 0).to(".a", { x: 100 }, "intro");
tl.play("outro"); tl.pause(); tl.reverse(); tl.restart();
tl.progress(0.5); tl.time(2);
```

### 嵌套 Timeline
```javascript
const master = gsap.timeline();
const child = gsap.timeline();
child.to(".a", { x: 100 }).to(".b", { y: 50 });
master.add(child, 0);
```

### Timeline 默认值
```javascript
const tl = gsap.timeline({ defaults: { duration: 0.5, ease: "power2.out" } });
```

---

## 三、框架集成

### React / Next.js
```javascript
import { useGSAP } from "@gsap/react";
gsap.registerPlugin(useGSAP);

const container = useRef(null);
useGSAP(() => { gsap.to(".box", { x: 100 }); }, { scope: container });
```
- ✅ 用 useGSAP() 而非 useEffect
- ✅ 传 scope 限定选择器范围
- ✅ 卸载时自动 cleanup
- ✅ contextSafe 包裹回调
- ❌ 不在 SSR 期间运行 GSAP

### Vue 3
```javascript
import { onMounted, onUnmounted, ref } from "vue";
const container = ref(null);
let ctx;
onMounted(() => {
  ctx = gsap.context(() => { gsap.to(".box", { x: 100 }); }, container.value);
});
onUnmounted(() => { ctx?.revert(); });
```

### Svelte
```javascript
import { onMount } from "svelte";
let container;
onMount(() => {
  const ctx = gsap.context(() => { gsap.to(".box", { x: 100 }); }, container);
  return () => ctx.revert();
});
```

### Nuxt 4
使用 composable 获取类型化 GSAP 访问和懒加载插件。

### 框架通用原则
- ✅ 组件挂载后才创建动画
- ✅ 用 ctx.revert() 清理
- ✅ 选择器限定在组件根
- ✅ ScrollTrigger 创建在 gsap.context() 内
- ❌ 不用全局选择器

---

## 四、常用插件

### 注册
```javascript
import { ScrollToPlugin, Flip, Draggable } from "gsap/ScrollToPlugin";
gsap.registerPlugin(ScrollToPlugin, Flip, Draggable);
```

### ScrollToPlugin
```javascript
gsap.to(window, { duration: 1, scrollTo: { y: 500 } });
gsap.to(window, { duration: 1, scrollTo: { y: "#section", offsetY: 50 } });
```

### Flip（布局动画）
```javascript
const state = Flip.getState(".item");
// 修改 DOM
Flip.from(state, { duration: 0.5, ease: "power2.inOut" });
```

### Draggable
```javascript
Draggable.create(".box", { type: "x,y", bounds: "#container", inertia: true });
```

### SplitText
```javascript
const split = SplitText.create(".heading", { type: "words, chars" });
gsap.from(split.chars, { opacity: 0, y: 20, stagger: 0.03 });
```
> ⚠️ DrawSVG、MorphSVG、CustomEase 等稀有插件 → `gsap-advanced`

---

## 五、工具函数（gsap.utils）

```javascript
gsap.utils.clamp(0, 100, 150);           // 100
gsap.utils.mapRange(0, 100, 0, 500, 50); // 250
gsap.utils.normalize(0, 100, 50);        // 0.5
gsap.utils.interpolate(0, 100, 0.5);     // 50
gsap.utils.interpolate("#ff0000", "#0000ff", 0.5);
gsap.utils.random(-100, 100);
gsap.utils.random(["red", "blue", "green"]);
gsap.utils.snap(10, 23);                  // 20
gsap.utils.snap([0, 100, 200], 150);
gsap.utils.toArray(".item");
gsap.utils.pipe(normalize, mapFn, snap)(value);
gsap.utils.wrap(0, 360, 370);             // 10
// 省略 value 参数 → 返回可复用函数
// gsap.utils.selector(scope) 在组件内做范围选择
```

---

## 最佳实践

- ✅ Transform 别名优先于原始 transform 字符串
- ✅ autoAlpha 替代 opacity 做淡入淡出
- ✅ Timeline 替代 delay 链式调用
- ✅ gsap.matchMedia() 做响应式和 reduced-motion
- ✅ 所有插件注册一次
- ❌ 不动画 layout 属性（width/height/top/left 等）——能 transform 就别动 layout
- ❌ 多个 from()/fromTo() 叠加时记得 `immediateRender: false`
- ❌ 不在组件挂载前创建 tween
