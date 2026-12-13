---
name: deepseek-adapter
description: "视觉与验证适配层：把「肉眼看/主观判断」转成可复现的量化方案（DOM/CSS 计算、OOXML 解剖、测量脚本），需要直接看图时调 vision-assist。触发：需要视觉验证、界面/排版/格式检查、优化流畅度、模型适配。注意 DeepSeek V4.1 Flash 已原生多模态可直接看图——本 skill 的价值是「精度与可复现性」，不是「能力所限」。"
license: MIT
metadata:
  version: "2.0.0"
  category: model-adaptation
  author: hanako
  updated: "2026-09-11"
triggers:
  - DeepSeek 适配
  - 视觉判断
  - 模型适配
  - 肉眼看
  - 视觉验证
  - 程序化分析
  - deepseek-adapter
default-enabled: true
---

# DeepSeek Adapter · 视觉与验证适配层

## 定位（2026-09-11 重写）

**前提已经变了**：DeepSeek V4.1 Flash（`deepseek-flash`）**原生多模态视觉理解**，agent 本身就能直接看图。
旧版本文里"DeepSeek 不能肉眼看页面/图片"的说法**已作废**。

所以本 skill 的价值不再是"能力所限的绕路方案"，而是**精度与可复现性**：

> 同一张 PPT，让模型"看着说有没有溢出"——每次答案可能不同；
> 用 XML 量出文本框边界 vs 幻灯片边界——每次答案完全一致，且能定位到具体形状。

**能量化的事，不要用眼睛判断。** 这不只是省钱，是让结论可复核、可回归。

## 当前模型体系（2026-09-11 官方核实）

| 模型 | 用途 | 说明 |
|------|------|------|
| `deepseek-flash` | **主模型** | = **V4.1 Flash**，原生多模态（文本+图像），1M 上下文，推理+代码+视觉一体 |
| `deepseek-v4-pro` | 已弃用 | 2026-09-14 12:00 起官方全部路由到 V4.1 Flash，最迟届时从列表移除 |
| ~~`deepseek-v4-flash-vision-exp`~~ | **已下线** | 2026-09-10 下线，兼容期路由到 V4.1 Flash |
| ~~`deepseek-v4-flash`~~ | **已下线** | 同上 |

## 适配铁律

**遇到"需要肉眼看/视觉判断"的任务，按顺序选：**

1. **程序化分析（首选）**：把"看"转成"量"——DOM/CSS 结构分析、OOXML 解析、像素/坐标计算、测量脚本
   → 理由：**可复现、可定位、可回归**；同一输入永远同一结论
2. **直接看图（次选）**：主模型已原生多模态，可直接接收图片；需要脚本化/批量/单独输出时调 `vision-assist`
3. **诚实标注**：两者都不可行时，明说"无法视觉验证"，给替代方案，不猜

### 什么时候该直接看图

- 判断**语义内容**（这是什么设备 / 这个界面在表达什么 / 图表趋势）
- 判断**主观观感**（丑不丑 / 像不像那个牌子 / 视觉层次够不够）
- 一次性、不需要回归验证的场景

### 什么时候该程序化

- 判断**几何/数值**（是否越界、重叠、溢出、对齐、字号一致）
- 需要**反复回归**（每次改完都要再查一遍）
- 需要**定位到具体对象**（第 3 个文本框、B 列第 7 行）

## 已适配的 skill（模式库）

| skill | 原视觉判断 | 量化方案 |
|-------|-----------|---------|
| frontend-design | 肉眼看布局 | computed style 分析（DOM 位置/尺寸/溢出） |
| gsap-performance | 肉眼看流畅度 | frame-budget.js 测量脚本（p95_ms < 16.67） |
| pptx-pro / pptx-native-pipeline | 肉眼看 PPT 排版 | XML 结构分析（越界/溢出/重叠/表头对齐） |
| office-format-analyzer | 肉眼看格式 | OOXML 逐段解剖（字体/字号/样式/继承） |
| vision-assist | （本身即视觉工具） | `vision.py`，默认 `deepseek-flash` |

## 适配动作（新 skill 或未适配 skill）

1. 识别具体视觉判断点（布局？流畅度？格式？语义？）
2. 选择方案：**几何/数值/需回归 → 程序化；语义/观感/一次性 → 直接看图**
3. 在 skill 中标注 `Adapted: {方案}`
4. 补测量脚本 / 分析代码 / vision.py 调用

## 视觉任务入口

- **主循环内直接看图**：把图片作为输入交给主模型即可（V4.1 原生支持）
- **脚本化调用**：`python skills\vision-assist\vision.py <图> "问题"`，默认走 `deepseek-flash`
- **多图对比**：`vision.py --multi a.png b.png "综合问题"`

## 与 agent-evolver 的协作

本 skill 是 **agent-evolver 的 Phase 3/4 引用的适配层**：

- **Phase 3（候选评估）**：agent-evolver 评估候选 skill 时，先查"该 skill 是否依赖视觉判断"→ 是 → 走本 skill 的适配方案转换
- **Phase 4（交叉合成）**：本 skill 提供"生成测量脚本 / 分析代码 / 调用 vision.py"的落地动作

> 注意：agent-evolver 常驻层已下沉到按需层（详见 `skills\INDEX.md`），需要时按索引加载。

## 变更记录

- **2026-09-11 v2.0**：V4.1 Flash 上线后重写。删除"DeepSeek 不能看图"的失效前提；
  删除 `deepseek-v4-flash-vision-exp` / `deepseek-v4-flash`（均已下线）；
  删除"不要绕 kimi-k3"的过时说明；把定位从"能力绕路"改为"精度与可复现性"。
- v1.0（历史）：基于 DeepSeek 纯文本时代的视觉适配方案
