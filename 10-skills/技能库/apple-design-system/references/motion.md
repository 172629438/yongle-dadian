# 动效（Motion · 弹簧物理与转场纪律）

> 来源：WWDC18-803「Designing Fluid Interfaces」（交互物理圣经）+ WWDC23-10158「Animate with springs」+ WWDC18-10145「Enhance your UI animations and transitions」+ WWDC19-810（多模态同步）+ 社区复刻经验（标注）。
> 用法：任何动效设计先过本文件——核心 = 弹簧双参数 + 取值判据 + 三条打断铁律 + 调参决策流。全文转录与 visionOS 红线汇总的**源档案在另一台实例（本机未同步）**，本机只能用本文件的数值表。

## 弹簧双参数模型

**Apple 已发布推荐值**：

| 交互 | Damping | Response |
|---|---|---|
| 默认 UI 弹簧 | 1.0 | 0.3–0.4 |
| Move / reposition（如 PiP） | 1.0 | 0.4 |
| Rotation | 0.8 | 0.4 |
| Drawer / Sheet | 0.8 | 0.3 |

- **bounce 记法**（WWDC23-10158）：bounce -1…1（正=弹、0=平滑、负=压扁）；0 = 最万能默认；15% ≈ 尚不明显；30% ≈ 明显；**> 0.4 慎用区**；预设 smooth / snappy / bouncy；"A spring doesn't need to bounce to make a great animation."；
- **系统默认** dampingFraction ≈ 0.825（"略欠阻尼"是平台品味的基线）；
- **阻尼比三区**：<1 回弹（仅当"弹跳本身是信息"）｜=1 临界（最快无振荡——导航这类信任表面用）｜>1 迟缓（高频 UI 禁用）；
- **动量投影**（WWDC18-803 示例代码）：`project(v, d=0.998) = (v/1000)·d/(1−d)`（d=0.99 更"脆"）；`target = nearestSnapPoint(current + project(releaseVelocity))`；
- **速度交接**：`relativeVelocity = gestureVelocity / (target − current)`；
- **橡皮筋**：`rubberband(o, dim, c=0.55) = (o·dim·c)/(dim + c·|o|)`；
- **手势细节**：~10px 迟滞带；按下即响应；松手后从呈现值续动画；反转判定用**速度符号**而非位置；二维运动分解 X/Y 独立弹簧；暂停检测用**加速度**而非计时器（"the faster you stop, the faster we can detect it"，803 [674-690]）。

## 弹簧取值判据（WWDC18-803）

- **从 100% damping 起步**；按动量判据调整：**无动量手势 → 100%；自带动量（滑动/抛掷）→ 80%**（Music app 双击 vs 滑动案例）。
- 心智注记："刻意不用 duration 描述弹性"——弹性是双参数物理（damping + response），时长是它的结果而非输入。
- perceptual duration ≠ settling duration（感知时长与安定时长是两回事）。

## 三条打断铁律

1. 任何动画可中途杀死（"interruptible at will"）；
2. 永远从当前 on-screen 值开始，不跳回逻辑值；
3. 速度穿过 retarget 不断裂（避免"砖墙"）。

## 转场打断纪律（WWDC18-10145 + iOS18 语义）

- "Be ready for a new transition to start at any time."——随时可打断；代码里不要写"如果正在转场就跳过"这类分支；
- 不区分"在转场中"状态（打断是常态，不做特例处理）；临时转场状态若必须有，用 viewDidAppear / viewDidDisappear 重置（必然在转场结束时调用）；
- **push 被打断即转化为 pop**（iOS18）：push 进行中触发 pop——push 不取消，而是立即完成到 Appeared 状态，同一 run loop 内启动 pop；取消 pop 则完成后直接回到 Appearing → Appeared；
- **zoom transition（iOS18）**：cell 变形为目标视图、全程可交互（可抓取拖动）；closure 在 zoom in / out 都会执行，应捕获**稳定标识符**而非视图（防 collection view 复用）。

## 软边界与平滑帧

- 触摸越界用**橡皮筋**缓动（公式见上，c≈0.55）——"softly indicating boundaries"；反面是"hit a wall"（用户无法区分冻结与边界）；
- "It's not just about framerate. It's what's in the frames."——同速度下 30fps 会频闪（strobing）、60fps 可支撑更快的平滑移动；超帧率限速的补充手段：motion blur（帧内烘焙运动信息）或 motion stretching（沿运动方向拉伸——iPhone X 图标展开即此技）；
- **感知时长 ≠ 沉降时长**：弹簧数学上永不停止，"移除时刻"（settling duration）依赖多因子、不可预测——**不要**把它挂在用户可见的 UI 变更上；要"大部分完成时"做事，用 completion handler（基于感知时长，可预测）。多属性动画的起止时间**本来就不该对齐**（物理世界的摩擦即如此）。

## 动效红线与延迟预算（含 visionOS 章）

**visionOS / HIG 红线（写死进检查清单）**：
- 避免约 **0.2 Hz** 的持续振荡（人最敏感频率；必须振荡时压低振幅或加半透明）；
- 避免视野边缘运动（周边视觉极敏感，可能引发"自己在动"错觉）；
- 大物体运动：提高半透明或降对比（让人能"看穿"）；大覆盖物（窗口）移动需额外谨慎；
- 对象重定位：淡出 → 移动 → 淡入；虚拟世界旋转禁用（替代：快速淡出 + 瞬时换向）；
- 动效必须可被系统设置降级/替代（haptics、音频）；不可作为唯一信息通道；高频 UI 交互不加装饰动效。

**延迟预算**：
- 双击判定会给单击带来约 **0.5 秒**延迟（等待第二击）——能不加就不加；
- 其余交互（tap / press / 滚动）延迟清零：touch-down 立即高亮、抬手才确认（可拖出取消、拖回恢复）。

## 多模态同步（WWDC19-810 + 803'17）

- 三原则：**causality**（因果清晰）/ **harmony**（声光触**同帧**对齐——任何延迟破坏幻象）/ **utility**（克制："It is often a good idea not to add sound in haptics."）；
- **声音塑形触觉**：sharp 声音 → 感知触感更 sharp（感官合成）；
- 声音工艺箱（803'17）：频谱图定位 / 去开头静音 / 降噪 / 低频过滤 / 目标设备耳机实测。

## 一致性（跨组件同族）

- 同 App 乃至同系统内行为必须像"一个家族"（两种不同机制的操作，页面移动观感必须同源）；
- **质量（mass）可按语义分配**：概念更轻的内容给更少质量（Photos 内容）、概念更重的给更多（App 切换）；
- 弹跳只做信号（有动量时回报 / 教学暗示"按更大力会有更多"），不做装饰——**禁止全站 bounce 品牌化**；
- 复刻者三宗罪（物理底稿总结）：① 到处欠阻尼弹跳；② 定长 tween 转场却承诺可打断（会瞬移/暂停/丢速度）；③ 松手清零速度（把手指支付的动能扔掉）。

## 调参决策流（六步 · 从需求到参数）

1. 定场景：手势驱动（动量判据 / retarget / 投影 / 迟滞）还是离散触发（bounce / duration / 转场）？
2. 手势驱动 → 起手 100% damping / bounce 0；手势带速度 → 降 damping 至 ~80%；轻甩终点用**投影公式**而非最近端点；
3. 离散触发 → 先定 duration（感知节奏），再调 bounce：15% 微调尾感 / 30% 明确弹感 / 40% 封顶；
4. 可打断性核查：打断保速度？松手丢没丢动能？转场做了"随时开始"的容错？
5. 平台红线核查：0.2 Hz 振荡 / 边缘动效 / 大物体运动 / 世界旋转 / 双击延迟预算（visionOS 场景加读 `spatial.md` E 节）；
6. 一致性核查：同族手感、质量语义分层、弹跳只做信号。

## Web 化实现要点（emilkowalski 蒸馏对照 · 2026-10-16 增）

> 来源：emilkowalski/apple-design（46.6k★，把 WWDC 设计翻译为 web 可执行规则；原文报告存于另一台实例，本机未同步）。以下为与本文互补的 web 实现增量。

- **手势驱动交互避免 CSS transition / @keyframes**（不可打断、无速度感知）——用 spring 库（Motion / Framer Motion）或 JS 弹簧；
- **Pointer Events + setPointerCapture**：保证拖拽 1:1 与"从任意位置抓住"；
- **空间一致性**：元素"从哪出、从哪回"；`transform-origin` 锚定触发元素；可逆转场用镜像缓动；
- **Hint（预告）**：中间帧预告终点方向（如 Control Center 模块"朝手指长出"）——提前给用户方向感；
- **减少动态（Reduced Motion）三查询**：`prefers-reduced-motion` / `prefers-reduced-transparency` / `prefers-contrast: more`；降级用 **cross-fade，不用 slide/spring**；
- **动画审核法**：交互原型先于静态稿；真实设备慢放 / 逐帧审动效——常规速率下察觉不到的错帧，慢放会现形。

## 时长参考（web 化映射 · 社区归纳，非 Apple 官方表）

hover ~100ms / press ~150ms / modal ~250ms / transition ~350ms。
