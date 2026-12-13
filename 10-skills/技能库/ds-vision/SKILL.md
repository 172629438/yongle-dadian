---
name: ds-vision
description: "视觉任务唯一入口（原生看图）。触发：看图/截图、图表分析、UI 评审、多图对比、小字 OCR、视频抽帧、元素定位、PPT或PDF 逐页评审与交付检查打分。NOT for 像素级测量/帧率→脚本；NOT for 生成排版PPT→pptx-pro / ppt-master。"
default-enabled: true
---

# DS Vision — 视觉任务唯一入口

> **2026-09-11 重构**：DeepSeek V4.1 原生具备多模态视觉与推理能力。
> **旧规则作废**：不再有"因为模型看不见，所以把肉眼判断一律转成脚本"这条规则。脚本只在模型不擅长的地方兜底。
> 本技能吸收了已退役的 deepseek-adapter（视觉适配决策树）。

## 一、决策树（先判断要"什么"）

```
遇到视觉需求
  ↓
├─ 要"理解"：这张图讲了什么 / 布局 / 图表趋势 / 风格评价 / 界面好不好看
│   → 直接用原生视觉读（会话内图片直接看；批量/脚本场景用 st_ds_vision.py）
│     **且必须走完五层（L1→L5）：看一眼不算理解**
│
├─ 要"精确文字"：小字、长截图、聊天记录、密集表格
│   → %HANAKO%\ocr_layer.py（OCR 混合：RapidOCR 提字 + 视觉防脑补）
│
├─ 要"精确数值"：像素坐标、尺寸、颜色值、帧率、溢出/重叠检测
│   → 测量脚本（layout-validator / frame-budget / pixel_diff）
│
├─ 要"批量"：整份 PPT / PDF 逐页评审
│   → %HANAKO%\tools\vision_qa.py <file> [页码]（原 ppt_vision_qa.py 已归档）
│
├─ 要"视频"：抽帧 + 时间线
│   → %HANAKO%\video_vision.py <video.mp4> --every 5
│
└─ 要"检索"：从截图库里找相似的
    → 检索能力由 vision-toolkit 承担（vision_rag.py 已归档，见文末修正）
```

**一句话分工**：原生视觉负责"是什么"，脚本负责"是多少"。

## 二、读图硬钩子（不可跳过）

选出通道之后，任何读图都必须走完五层再收口：

- **L1 整体**（必读）→ **L2 局部** → **L3 细节** → **L4 文字**（必读 · 逐字）→ **L5 关系**（必读 · 异常点）
- **按类型加权**：GUI 截图重 L5 坐标；数据图表重 L4 轴与图例 + L5 趋势；设计稿重 L3 量化；照片重 L3 状态；扫描件以 L4 为主
- **收口三段式**：判断（是什么状态）+ 动作（动词 + 对象 + 参数）+ 置信度（哪层没读够、哪些是估）
- **回路**：L3/L4 出现影响结论的"不确定" → 换通道补证，最多两轮；仍不清就在置信度里标出，不许带着不确定下结论
- 每步判据、失败形态、自检六问 → `references/reading-protocol.md`（唯一事实源）

## 三、工具清单

| 工具 | 用途 | 用法 |
|---|---|---|
| 会话内图片 | **首选**：图片直接作为附件，直接看，无需脚本 | 直接读图 |
| 脚本化调用 | 独立/批量/单独输出的视觉调用 | `python %HANAKO%\skills\vision-assist\vision.py <图> "<问题>"`（默认 `deepseek-flash`） |
| `ocr_layer.py` | 密集文字的 OCR 混合提取（表格/文档优先） | `... <图> "<问题>" [--table] [--pro]` |
| `tools/vision_qa.py` | PPT 逐页视觉 QA（渲染走 WPS COM） | `python %HANAKO%\tools\vision_qa.py <file.pptx> [页码]` |
| `video_vision.py` | 视频抽帧逐帧分析 | `... <video.mp4> --every 5` |
| vision-toolkit | 像素级精确工具（定位/裁剪/追踪/主色/长截图 OCR） | `vision-toolkit\bin\{{glance,ground,detect,trace,crop}}` |

> ⚠ **2026-09-20 修正**：`ds_vision.py` / `ds_vision_enhance.py` / `diff_vision.py` / `vision_rag.py` / `vision_ui.py` / `bench_vision.py` **已归档**至 `%HANAKO%\archive\cleanup-20260920\root-vision-scripts\`（能力由 `vision-assist` 技能 + `vision-toolkit` 承担）。本表已改用现役工具；需要旧脚本可从归档取回。

## 四、边界与 Gotchas

1. **先看，再决定要不要脚本**——不要习惯性把视觉问题转成脚本。
2. **多图对比必须一次调用**——分开描述再脑内对比 = 两个幻觉面（对脚本是传多个文件参数；会话内是把多张图一起给）。
3. **小字 OCR 仍需工具兜底**——原生视觉对小字/低清有偏差，文字关键场景先 region 放大或走 `ocr_layer.py`。
4. **像素/帧率只能靠脚本**——语义结论 + 数值证据双轨交付。
5. **图片只能放 user 消息**（放 system/assistant 会 400）。
6. **`--detail low` 省 token**（512×512），快速判断用 low，精细分析用 original。
7. **常规理解不要用 `--tile`**——实测多尺度分块会把语义单元切碎，常规场景反而降分；只在确实小字/大图时用。

## 五、关联
- 消费端：huashu-design（设计评审）、ppt 系列（视觉 QA）、office-documents（扫描件）、aethel-redesign（程序化验证叠加）
- 设计基准：`%HANAKO%\design-systems\longi-ess-intro.md`（隆基储能视觉规范）
- **L3 量化口径**：设计稿的配色比例、字号阶梯、间距基准一律引 `aesthetic-core\references\design-numbers.md`（60-30-10 / 8pt / 1.25 阶梯），只引用、不复制、不另立标准
- 交付铁律见 `%HANAKO%\AGENT-CONFIG.md` §8.1
