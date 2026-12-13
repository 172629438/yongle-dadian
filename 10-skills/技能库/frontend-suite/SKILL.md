---
name: frontend-suite
license: MIT
metadata:
  version: "1.0.0"
  category: frontend
  author: hanako
description: '统一前端设计与开发体系：设计规范、界面构建、动效、可视化大屏、代码质量全流程。总入口编排 ui-ux-pro-max、web-design-guidelines、frontend-design、frontend-dev、gsap-*、datav-dashboard。不用于桌面/原生应用与纯后端。'
triggers:
  - 前端
  - 网页
  - 界面
  - 设计系统
  - 动效
  - 图表
  - 大屏
  - 落地页
  - dashboard
  - frontend
  - web design
  - UI
  - animation
  - GSAP
default-enabled: true
---

# frontend-suite · 统一前端设计与开发体系

## 定位

把前端相关技能融合为一个**设计→开发→动效→可视化→质量**全链路，按任务路由子技能。

## 工作流路由表

| 任务阶段 | 路由到 | 说明 |
|---------|--------|------|
| 设计规范/参考 | ui-ux-pro-max | 79 风格（50 启用）、192 配色、74 字体组合、119 UX 规则；`ui-ux-pro-max/scripts/search.py --design-system` 可直接出令牌 |
| 设计原则 | web-design-guidelines | 网页设计规范 |
| 界面构建 | frontend-design | 生产级界面（含布局验证） |
| 前端实现 | frontend-dev | 前端代码实现 |
| 动效 | gsap-core/timeline/scrolltrigger/plugins | GSAP 动效（按需细分） |
| 数据可视化 | datav-dashboard / python-dataviz | 图表/大屏/数据分析可视化 |
| 设计生成 | huashu-design | 设计稿/视觉生成 |
| **现代 Web 平台写法** | **modern-web-guidance** | 写/改任何 HTML·CSS·客户端 JS 前先查：CLI `npx -y modern-web-guidance@latest search "<2-5 词>"` → `retrieve "<id>"`；209 篇 guide 本地在 `..\modern-web-guidance\guides\`；含 Baseline 兼容与降级判据 |
| 质量 | frontend-design 内置 QA / code-review-and-quality | 布局/代码质量 |

## 典型工作流

### 场景 1：做一个科技感落地页
```
0. aesthetic-core 立方向（有品牌跟品牌；无则商议/承诺可命名方向）
1. ui-ux-pro-max 选风格（如深色冰蓝）+ 色板 + 字体
2. web-design-guidelines 对齐设计规范
3. frontend-design 构建界面
4. gsap-* 加动效（入场/滚动）
5. frontend-design 布局验证 + aesthetic-core 终检（反 AI 味清单）
```

### 场景 2：数据大屏
```
1. datav-dashboard 大屏布局
2. python-dataviz 图表
3. ui-ux-pro-max 配色/风格
4. gsap-advanced 联动
```

### 场景 3：前端代码审查
```
1. frontend-dev 实现
2. code-review-and-quality 审查（前端 5 轴）
```

## 选择规则

1. **设计先行**：任何界面任务先 ui-ux-pro-max 定风格，再实现
2. **动效按需**：GSAP 拆 4 个子技能（core / advanced / performance / scrolltrigger），只加载需要的（简单动效 gsap-core 即可）
3. **可视化分类**：网页图表用 datav-dashboard，数据分析图用 python-dataviz
4. **质量后置**：构建完必过布局/代码质量验证
5. **审美内核**：任何界面任务先加载 `aesthetic-core`（视觉决策树 + 立方向 + 两遍工作法），交付前过其终检清单
6. **平台知识先行**：具体到某个 HTML/CSS/JS 能力怎么用（dialog/popover/anchor/container query/view transition/scroll-driven/field-sizing/oklch/INP…）时，**先 `modern-web-guidance` 查再写**——模型训练数据里这类 API 的过时写法极多，凭记忆写必踩旧范式；它是平台事实层，`aesthetic-core` 是审美层，两者不互替

## 审美内核（aesthetic-core）

设计质量由共享内核保障（2026-10-14 接入）：
- **动手前**：视觉决策树定形态（"设计作品"vs"解释性视觉"）+ 立方向——有品牌/设计系统严格跟随；没有则商议 2-4 个可命名轴候选或承诺 bold 方向并写假设；**绝不让第一个默认方案直接落地**
- **执行中**：两遍工作法（token 计划 → 对照 brief 审独特性 → 再实现）；动效守确定性纪律（render(t) 纯函数/固定 seed/闭式弹簧，spatial 可回弹、effects 不可过冲）
- **交付前**：终检 = 反 AI 味五域清单（40+ 条）+ 无障碍底线（真元素/对比 4.5:1/触摸 ≥44px/reduced-motion）+ 回读验证
- 细节与档案索引见技能 `aesthetic-core` 与 `design-systems\opus55\机制档案\`

## 注意事项

- 动效性能：gsap-advanced 有帧预算验证方法，交互重页面用
- 图表数据：datav/python-dataviz 强调真实数据，不占位
- 视觉验证：前端布局用 computed style 分析（**量化优先**），不靠肉眼——V4.1 Flash 能看图，但量出来的几何可复现、可定位

## 交付前体检（2026-10-20 建）

页面写完先跑 `python tools\design_audit.py <html>`：

- **P0**：主文字 vs 主背景对比度 <3.0
- **P1**：对比度 <4.5 / 字号阶梯相邻比 <1.15 / 颜色数超上限
- **P2**：圆角种类 >4（同心规则通常 2–3 种）

阈值按媒介分档：落地页与 Dashboard 用默认；高密度卡片用 `--no-step`。
判断类走 `..\aesthetic-core\references\delivery-checklist.md` §C 10 条（焦点/四态/键盘/窄屏/双主题）。

> 参数层：字号/色板/间距取自 `..\aesthetic-core\references\design-numbers.md` §二（网页栏）/ §三 / §五。

## 披露口径（modern-web-guidance）

**2026-11-12 小老板拍板：原样执行上游合同，不本地化收窄。**

用了 `modern-web-guidance` 并因此改了写法时，交付回复末尾必须带：

```
### Modern Web Guidance
- **`<guide-id>`**：<本次应用的非显而易见 API / CSS 覆盖 / 降级策略，以及它避免了什么坑>（"<该条规则或陷阱的原文短引，≤75 词>"）。
```

- 一条 guide 一个 bullet，1–2 句，第一人称；**只记本轮真正改动了代码的 guide**。
- 引用必须来自本轮 `retrieve` 的**实际输出**，禁止凭记忆写 id 或引文（上下文被压缩后重跑 search/retrieve，不靠回忆）。
- 查了但 0 条 guide 落地：写一句「本轮查了 X，为何未适用」，不列 bullet。
- 与「去模板、去 AI 腔」冲突时**以本条优先**：这是合同式披露，不是文体装饰，不参与反 AI 腔筛查。
