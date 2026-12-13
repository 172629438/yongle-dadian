# 输入通道（Inputs · 13 种交互方式规则）

> 来源：HIG Inputs 域全部 13 页（2026-10-16 采集；原文 `reports/raw/04-hig-inputs-*.md`）。
> 用法：设计非触屏或特殊输入（笔/眼动/表冠/手柄…）时查对应条目；多输入方式支持是 HIG 原则 5 的落点。

## 触控与笔

### 手势 Gestures
- **一致性**（tap = 激活/选择，勿挪用；勿为常见动作造新手势）；即时反馈；**手势不可用时明确指示**（否则被当成卡死）。
- 自定义手势三前提：**专属高频任务**（游戏/绘画）+ **易学**（描述不清 = 太难）+ **补充而非替换**标准手势。
- 避开系统手势（边缘滑动 / 手腕翻转 / 手掌查看）；避免要求特定手（惯用手 / 肢体差异）；别要求持续抬臂。
- visionOS：**间接手势（看 + 轻点）优先用于 UI**；直接手势留给近距对象；手周围留给系统。

### Apple Pencil 与 Scribble
- **触碰即画**（不要求先点按钮/进模式）；感知 tilt / force / azimuth / barrel roll；笔尖即内容（直接操控反馈）。
- 悬停：预览笔迹（不随高度变化）、**不触发动作**；squeeze 菜单单次离散、无损、靠笔尖显示。
- **Scribble 写作体验**：勿弹自动完成、隐藏 placeholder、**字段不移动不缩放**（"can make them feel like they've lost control"）、不自动滚动。

### 相机控制 Camera Control
- **只用 SF Symbols**（不支持自定义）；slider 给单位/符号（EV、%）；prominent values 系统吸附；不与 overlay 重复控件。
- 常用控制居中；轻按重开记住上次控制。

### 数字表冠 Digital Crown
- **导航锚定**（watchOS 主导航）+ **始终有触屏备份**；非导航场景用于**检查数据**（拨动看时区）。
- **必须视觉反馈**（无反馈 = 以为无效）；**速度匹配转动**；默认 haptic（可关 detents；行高差异大用线性 detents）。

### 操作按钮 Action Button
- 标签 **≤3 词、动词开头、现在时**（"Start Race" 而非 "Started Race"）；不离开当前上下文（用 Live Activities / snippets 轻量承接）。
- "**Prefer using subsequent button presses to support additional functionality rather than to stop or conclude a function.**"

## 眼动与焦点

### 眼动 Eyes（visionOS）
- 内容距离 **≥1 米**；标准组件优先；减少视觉噪音与周边运动（"people tend to respond automatically by looking at it"）。
- 间距硬数值：元素边缘 **≥16pt** 或中心距 **≥60pt**；**交互项给圆形状**（"eyes tend to be drawn toward the corners"——越圆越易稳定注视）。
- 自定义 hover：主视图至少一个保持不变（视觉稳定）；延迟选择可选（即时/短/长）；必须戴 Vision Pro 实测。

### 焦点与选择 Focus and Selection
- **系统焦点效果优先**（自定义仅绝对必要）；**不无故改变焦点**。
- **tvOS 全部元素必须可达**；focus group 顺序 = 阅读序；primary item 自动聚焦；tvOS 焦点状态最多 5 种（放大需大尺寸资源）。
- 列表 = 整行高亮（白字 + accent 底）优于 focus ring；文本框/搜索框用 focus ring。

## 键盘、指针与游戏

### 键盘 Keyboards
- **Full Keyboard Access 支持**（设置里可测）；"**don't repurpose standard keyboard shortcuts**"；自定义快捷键限最常用 app 专属命令。

### 指针设备 Pointing Devices
- 不重定义系统级手势（Dock/Mission Control 保留）；多输入模式体验一致。
- **命中区 padding：带边框元素 ~12pt；无边框元素 ~24pt**；多选（指针框选）；自定义指针 accessory 简洁。
- hover 效果按元素类型选（行类元素别用 scale——会挤邻行；小间距元素用 tint）。

### 游戏控制 Game Controls
- **常用控件 ≥44×44pt；次级（菜单）≥28×28pt**；**移动 = 左侧、相机 = 右侧**；避开系统特性（Home indicator / Dynamic Island）与输入区。
- **可见 + 触觉按压状态**（手指遮挡也能看到发光反馈）；图标表意（勿用 A/X/R1 抽象名）；**组合功能**（避免多键同时按）。
- 自动检测手柄；用符号而非文字指代手柄按钮；键位可自定义。

### 遥控器 Remotes（tvOS）
- 标准手势做标准动作；焦点方向 = 手势方向；**press（有意）vs tap（易误触）**；"avoid responding to taps during live video playback"。
- **Back 按钮**：几乎总是回父级（顶层 = Home Screen）；游戏中 = 暂停菜单（防连按误退）；长按 = 任意处回主屏。

## 环境类

### 近场交互 Nearby Interactions
- 从物理世界找灵感（"bringing the devices close together makes the task feel rooted in the physical world"）。
- **距离引导**（越近越清晰：圆环脉冲式反馈）；**持续反馈**（方向 + 距离不间断）；**多反馈类型**（面向环境用声音 + 触觉）。
- **不作为唯一方式**（必须给替代）；引导竖持（横持降低精度）；告知遮挡物影响。

### 陀螺仪与加速度计 Gyro and Accelerometer
- "**Use motion data only to offer a tangible benefit**"（健身反馈 / 游戏增强）；非游戏场景避免直接操控界面（难复现、耗电、部分人难做）；避免只为"有数据"而采集。
