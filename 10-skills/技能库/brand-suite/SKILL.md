---
name: brand-suite
description: '品牌化文档生成引擎：从 docx/pptx/xlsx 模板提取品牌为可复用 Brand Profile → 校验 → 按 Profile 生成品牌化文档。三格式共用同一引擎。触发：提取我们的品牌、套公司模板、用 brand kit、按模板出一份。不适用无品牌档案的一次性编辑。不用于：单个格式（docx / pptx / xlsx）的具体产出作业，走 brand-docx / brand-pptx / brand-xlsx；品牌档案的抽取与校验本身走本技能的 extract 流程。'
---

# brand-suite · 品牌化文档引擎

三种格式（Word / PowerPoint / Excel）此前各有一份 SKILL.md，章节结构逐字一致、重复率约 85%，
差异只在「Authoring」一段。现收敛为一个入口 + 一份公共契约 + 三份格式规格。

## 何时使用

- 手上有一份**品牌模板**（.docx / .pptx / .xlsx），要按它的品牌产出新文档
- 需要把品牌提取成可复用的 Profile，后续批量生成
- 目录里有 `./brand-kit`

**不用**：一次性改稿（minimax-docx）、从零做 PPT（pptx-pro）、无品牌档案的自由创作。

## 格式路由（三条判据，从硬到软）

1. **模板文件扩展名** —— `.docx` → docx 规格，`.pptx` → pptx 规格，`.xlsx` → xlsx 规格
2. **用户措辞** —— 「给我 Word」/「做胶片」/「填工作簿」
3. **文档类型字段** —— 产出物是段落型文档 / 形状与版式 / 命名区域与单元格

判不出来时问一句，不要猜。

## 公共契约

三种格式共用，**只在这一份维护**：

→ `references/common-contract.md`

包含：七动词（三确定性 + 四模型辅助）、Hard Rules、Preflight、Agent Workflow、
Feedback、Internal Extract / Comprehend / Verify / Generate、Visual audit（两阶段）、
Current Guarantees and Limits。

## 格式规格

各自的 `Authoring` 段与格式专有约束：

→ `references/format-docx.md`（段落 / 样式 / 编号）
→ `references/format-pptx.md`（形状 / 版式 / 母版）
→ `references/format-xlsx.md`（命名区域 / 单元格 / 数值格式）

## 兼容入口

`brand-docx` / `brand-pptx` / `brand-xlsx` 三个技能保留为**薄壳**，触发词与职责不变，
正文指向本技能。这样既消掉了三份重复契约，也不打断外部对这三个名字的引用
（skill-orchestrator 的领域映射、office-suite / deck-suite / pptx-pro 的协同说明都还写着它们）。
