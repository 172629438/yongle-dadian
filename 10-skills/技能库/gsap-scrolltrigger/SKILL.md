---

name: gsap-scrolltrigger
description: "GSAP ScrollTrigger：滚动联动动画、固定元素、scrub。触发：滚动动画、视差效果、滚动时固定、跟随滚动进度。 GSAP ScrollTrigger — scroll-linked animations, pinning, scrub, triggers. Triggers when user needs scroll-driven animations, parallax effects, pin elements during scroll, or scrub animations with scroll position. Do NOT use for non-scroll animations, timeline-only sequences without scroll, or basic CSS scroll effects."
license: MIT
default-enabled: true
---

# GSAP ScrollTrigger

## When to Use This Skill

Apply when implementing scroll-driven animations: triggering tweens/timelines on scroll, pinning elements, scrubbing animation to scroll position.

## Registering the Plugin

```javascript
gsap.registerPlugin(ScrollTrigger);
```

## Basic Trigger

```javascript
gsap.to(".box", { x: 500, duration: 1, scrollTrigger: { trigger: ".box", start: "top center", end: "bottom center", toggleActions: "play reverse play reverse" } });
```

## Key Config Options

- **trigger** — Element whose position defines start/end
- **start/end** — Format: `"triggerPosition viewportPosition"`, e.g. `"top center"`, `"bottom 80%"`
- **scrub** — Boolean or number (smooth lag in seconds)
- **toggleActions** — Four actions: onEnter, onLeave, onEnterBack, onLeaveBack
- **pin** — Pin the trigger element while active
- **markers** — True for dev markers; remove in production

## Scrub

```javascript
gsap.to(".box", { x: 500, scrollTrigger: { trigger: ".box", start: "top center", end: "bottom center", scrub: true } });
```

## Pinning

```javascript
scrollTrigger: { trigger: ".section", start: "top top", end: "+=1000", pin: true, scrub: 1 }
```

## Timeline + ScrollTrigger

```javascript
const tl = gsap.timeline({ scrollTrigger: { trigger: ".container", start: "top top", end: "+=2000", scrub: 1, pin: true } });
tl.to(".a", { x: 100 }).to(".b", { y: 50 });
```

## Horizontal Scroll (containerAnimation)

```javascript
gsap.to(scrollingEl, { xPercent: () => ..., ease: "none", scrollTrigger: { trigger: ..., pin: ..., start: "top top", end: "+=1000" } });
```

## Refresh and Cleanup

- **ScrollTrigger.refresh()** — recalculate positions after DOM/layout changes
- **ScrollTrigger.getAll()** — get all instances; **.kill()** to destroy
- Always clean up in component unmount (use gsap.context + revert)