---
name: office-suite
license: MIT
metadata:
  version: "1.0.0"
  category: document-processing
  author: hanako
description: "统一 Office 文档工作流入口：Word/Excel/PDF 的读取、分析、生成、模板复刻、品牌化、格式审计；PPT 只做读取与转格式（制作走 deck-suite）。触发：文档、报告、方案、表格、合同、模板套用、品牌化文档、格式审计。"
triggers:
  - 文档
  - Word
  - Excel
  - PDF
  - PPT转换
  - 报告
  - 方案
  - 表格
  - 合同
  - 套模板
  - 品牌化
  - 格式审计
  - 导出文档
  - 导出为 Word
  - 生成 PDF
  - 做成 Excel
  - 做成 PPT
  - 格式转换
  - 格式互转
  - 转成 md
  - 转成 Markdown
  - 转成 markdown
  - markitdown
  - 文档转 Markdown
  - 转成 PDF
  - docx 转 pdf
  - document
  - docx
  - xlsx
  - pptx
  - spreadsheet
  - template
default-enabled: true
---

# office-suite · 统一 Office 文档工作流

## 定位

把分散的文档技能融合为**一个工作流**：从"读取理解"到"分析"到"生成"到"品牌化"到"格式审计"，
按任务自动路由到最合适的子技能，避免 agent 选错工具。

## 工作流路由表

| 任务阶段 | 路由到 | 说明 |
|---------|--------|------|
| 读取/理解 | office-documents | 读 docx/xlsx/pptx/pdf 内容 |
| 格式分析 | office-format-analyzer | 解剖格式（字体/字号/样式/布局） |
| 生成 Word | minimax-docx | 创建/编辑 docx（OpenXML） |
| 生成 Excel | minimax-xlsx | 创建/编辑 xlsx（含公式/样式） |
| 生成 PDF | minimax-pdf | 创建/格式化 PDF |
| 生成 PPT | **deck-suite**（Deck 域总链） | 做 deck/演示稿/汇报胶片时转 deck-suite，它内部再按需选 pptx-pro / pptx-native-pipeline / HTML 路线 |
| 品牌化 | brand-docx / brand-pptx / brand-xlsx | 提取品牌→生成品牌化文档 |
| 模板复刻 | template-replicator | 提取模板格式→按格式生成 |
| 转换 | office-documents / docling-parser / soffice / markitdown | 格式互转、解析（转换管线见「格式互转」节） |

> **内容终检（2026-10-14 接入）**：文档类交付的“文案质量”层过 `aesthetic-core`（文案域清单：AI 写作陈迹/填充语/未标注估算/生产过程残留）+ 本链既有格式校验；**代笔类文本（要像本人语气）走 `voice-transfer`；对外长文档交付前加一轮 `fresh-reader` 盲点测试**；视觉形态的文档（PDF 排版/图表）另过其五域清单。

## 典型工作流

### 场景 1：基于模板生成品牌化 Word 报告
```
1. template-replicator 提取模板格式（JSON 规格）
2. brand-docx 提取品牌（Brand Profile）
3. minimax-docx 按规格+品牌生成新文档
4. office-format-analyzer 验证格式一致性
```

### 场景 2：Excel 数据分析 + 导出
```
1. minimax-xlsx 读取/分析数据
2. minimax-xlsx 生成带公式/样式的报表
3. office-documents 验证
```

### 场景 3：PPT 商业方案
```
1. 转 deck-suite（Deck 域总链）—— PPT 类任务不在本技能内闭环
2. deck-suite 自己走：立观点 → 定语言 → 选版式源 → 造页 → 图表 → 体检 → 内容门 → 视觉验收
```

## 选择规则

1. **读取已有文档** → office-documents（不生成）
2. **创建新文档** → minimax-*（按格式）
3. **模板/品牌** → 先 template-replicator / brand-* 提取，再生成
4. **格式审计** → office-format-analyzer
5. **多步任务** → 按工作流串联，不跳步

## 注意事项

- 生成类任务：minimax-* 需 .NET/OpenXML 环境；纯文本简单生成可回退 python-docx/openpyxl
- 品牌化：品牌提取后复用（brand-kit 目录）
- 模板复刻：先提取规格 JSON，再驱动生成，避免"看着像"
- 审计：生成后必过格式/质量门

## 内容导出（并入原 work-export）

从**内容**（Markdown / 结构化数据 / 大纲）出发生成目标格式文档，与下节「格式互转」的
**从已有文件出发**相区分。本技能不实现生成逻辑，只做格式选择与导出编排。

### 格式选择决策树

```
用户需要导出什么格式？
├─ Word (.docx)
│   → minimax-docx（docx-js 生成 / pandoc 转换）
├─ PDF (.pdf)
│   → minimax-pdf（reportlab 生成 / soffice 转换）
├─ Excel (.xlsx)
│   → minimax-xlsx（openpyxl 生成）
├─ PowerPoint (.pptx)
│   → 转 deck-suite（本技能不直接闭环 PPT，见「域边界」）
└─ 多种格式
    → 按依赖顺序：源文档 → 派生导出
    → 例：先生成 docx，再从 docx 转 pdf
```

### 四条导出工作流

- **Markdown → Word**：确认 md 源内容 → `minimax-docx` 生成 .docx → Office/WPS 打开校验
- **Markdown → PDF**：确认 md 源内容 → 选管线（直接 reportlab / md-to-pdf；或经 docx 中转 → `soffice --convert-to pdf`）→ 渲染页面校验
- **数据 → Excel**：确认数据源（CSV / JSON / 数据库查询结果）→ `minimax-xlsx` 生成 .xlsx → 校验公式无错误、格式正确
- **大纲 → PPT**：确认大纲层级（标题/要点）→ 转 `deck-suite` 生成 .pptx → 缩略图预览校验

### 多格式导出的依赖顺序

多种格式并存时，先出源文档再派生：先生成 docx，再由 docx 转 pdf / html，
避免各格式并行生成导致内容不一致。

### 统一输出校验（生成侧）

| 格式 | 校验项 |
|------|--------|
| docx | Office/WPS 打开无报错，标题/段落格式正确 |
| pdf | 页数正确，无截断/空白页，中文无乱码 |
| xlsx | 公式无 #REF!/#VALUE! 错误，表头对齐 |
| pptx | 缩略图预览，文字不溢出，图片显示正常 |

每次导出后 MUST 输出校验结果与文件路径；中文文档默认使用思源黑体或微软雅黑。

## 格式互转（并入原 work-convert）

文件 → 文件的格式转换，与「内容 → 格式」的生成任务区分：这里从**已有文件**出发。

### 转换管线选择

```
源 → 目标
├─ docx → pdf
│   ├─ 首选：soffice --headless --convert-to pdf
│   └─ 备选：minimax-docx + minimax-pdf 技能链
├─ pptx → pdf
│   └─ soffice --headless --convert-to pdf
├─ xlsx → pdf
│   └─ soffice --headless --convert-to pdf
├─ * → md
│   └─ markitdown
├─ md → html
│   └─ 配合 CSS 模板生成 standalone HTML
├─ md → docx
│   └─ minimax-docx（pandoc / docx-js）
└─ md → pdf
    ├─ 经 docx 中转：md → docx → pdf
    └─ 直接：reportlab / weasyprint
```

### markitdown 补注（*→md 稳定用法）

`* → md` 一律走 markitdown，本环境已验证可直接调用；以下为稳定用法，避免每次重复处理安装与命令路径问题。

**稳定调用**（先确认源文件存在，避免覆盖现有 `.md`，优先输出到新文件名如 `*.markitdown.md`）：

```powershell
# 首选本地包装命令
.\.agents\tools\markitdown.cmd input.docx -o output.md
# 等价的模块调用
python -m markitdown input.docx -o output.md
```

- 直接输入 `markitdown` 失败，通常是 Python 的 `Scripts` 目录不在 `PATH`，改用上面的模块调用或 `.cmd` 包装即可。
- 转换后抽查文件头部，确认不是空文件。

**依赖策略**：不要用 `pip install "markitdown[all]"`，实测可能把主包错误回退到旧版本。更稳的是固定主包版本、单独补齐依赖：

```powershell
python -m pip install --upgrade markitdown==0.1.5
python -m pip install azure-ai-documentintelligence azure-identity openpyxl pandas pydub python-pptx speechrecognition youtube-transcript-api openai pathvalidate puremagic mammoth olefile xlrd pdfminer-six pdfplumber
```

**环境验证**：DOCX 已通过验证；PDF、PPTX、XLSX、音频、YouTube 转写依赖已补齐；Azure Document Intelligence 与 OpenAI 增强能力仍需各自凭证。

### soffice 管线

```powershell
# Word → PDF
soffice --headless --convert-to pdf input.docx --outdir output/

# PPT → PDF
soffice --headless --convert-to pdf input.pptx --outdir output/

# Excel → PDF
soffice --headless --convert-to pdf input.xlsx --outdir output/

# 批量转换
Get-ChildItem -Path "源目录" -Include *.docx,*.pptx,*.xlsx | ForEach-Object {
    soffice --headless --convert-to pdf $_.FullName --outdir "输出目录/"
}
```

- Windows 上 soffice 路径：`"C:\Program Files\LibreOffice\program\soffice.exe"`
- 中文文件名需确保终端编码支持
- 转换后检查输出文件非空；soffice 不可用时回退到 minimax-* 技能链式转换

### 转换后质量校验

| 转换方向 | 校验项 |
|---------|--------|
| → pdf | 页数合理、无空白页、中文无乱码 |
| → md | 内容完整、表格保留、无截断 |
| → html | 浏览器渲染正常、样式一致 |
| → docx | Office/WPS 打开无报错 |

每次转换后 MUST 校验输出文件；批量转换时输出进度信息。

## 域边界（与其他 total-suite 的分工）

| 任务 | 去哪 |
|---|---|
| PPT / deck / 演示稿 / 胶片 | **deck-suite**（本技能不再直接闭环 PPT） |
| 网页 / 落地页 / 大屏 / 前端界面 | **frontend-suite** |
| 研究 / 行业 / 竞品 / 政策 | **research-suite** |
| 储能方案（含测算与规范审核） | **ess-solution-suite** |
| 其余文档（Word/Excel/PDF/模板/品牌/格式审计） | 本技能 |

判据：只要交付物里出现"能投屏的页面"→ deck-suite；只要出现"要打印/传阅的文件"→ office-suite。两者可在一条流里前后调用，但归属分工不重叠。

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/office-suite/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

## 环境预检纪律（2026-10-18 借自 office-documents）

**每个生成/转换任务开工前先核能力，缺了就报、不静默降级：**

| 能力 | 检查 | 缺失后果 |
|---|---|---|
| docx 生成 | `python -c "import docx"` | 回退 python-docx 裸写（丢样式） |
| xlsx 生成 | `python -c "import openpyxl"` | 无法写公式/合并/样式 |
| pptx 生成 | `python -c "import pptx"` | 无法生成（走 deck-suite） |
| pdf 生成 | `python -c "import reportlab"` | 换 soffice/weasyprint 中转 |
| 文件转换 | `soffice --version` | 只能走技能链式转换 |
| `*→md` | `python -m markitdown --help` | 无法转换 |

两条硬规矩：

1. **失败时报告 message + 安装指引，不自动装依赖**（装什么包要用户知情）；降级必须先说「哪项能力缺失、影响什么、替代路径是什么」。
2. **openpyxl 保留公式但不计算公式**——如果计算结果重要且无重算引擎，必须明说「公式已写入但未在本地重算」，**不能拿读回的空值当结果报给用户**。

### Excel 公式边界（写公式前必查，2026-10-18 借自 minimax-xlsx）

交付环境的重算走 LibreOffice，它对后-2007 函数有硬边界：

- **禁用**（任何前缀都算不了）：`XLOOKUP` `XMATCH` `SORT` `FILTER` `UNIQUE` `SEQUENCE`
  - 溢出数组函数更阴：openpyxl 写的文件没有溢出元数据，只有区域左上角拿值，而重算仍报 `total_errors: 0` ——**干净退出掩盖静默错数据**。
  - 替代：查找用 `INDEX`+`MATCH`；排序 / 筛选 / 去重在 Python 里做完再写格。
- **必须加 `_xlfn.` 前缀**：`TEXTJOIN` `CONCAT` `IFS` `SWITCH` `MAXIFS` `MINIFS`（裸写一律 `#NAME?`）。
- **绿色重算 ≠ 数值正确**：`errors_found` 只说明「能算」，不说明「算得对」。差一位的范围、引错行会给出干净无错但数字错的文件。**先写 2–3 条公式验证取值，再铺开整张表。**
- **修现有文件不用 openpyxl round-trip**（会损坏 VBA / 数据透视 / 迷你图）——解包 → 改 XML → 重打包。

## 精读落地（2026-10-20 · 自 10-MANUAL-DIGEST §六 文档工程）

- **先做结构（增删改序）再改内容**；**不要手工复制 slide 文件**——用登记类脚本（它做全部登记）。`research/官方pptx-关键知识 §五`
- `writeFile()` 后**必跑 validate**；有问题**改生成器**，不手改打包后的 XML；zip 时**从目录内部**打包，先删旧输出（否则已删 part 残留）。`同 §五`
- **OOXML 三条通识**（与工具无关）：表宽必须求和 / PERCENTAGE 在部分渲染器坏 / 底纹 SOLID 变黑。`research/官方文档技能对比 §1.2`
- 官方色板与 Avoid 清单**只在「没有品牌/模板约束」时启用**；有客户模板时以品牌规范为准。`同 §1.1`

## 交付前判断清单

硬指标：`python tools\docx_format_audit.py <docx>`（格式一致性）；判断类走 `..\aesthetic-core\references\delivery-checklist.md` 的 **§A 通用 + §E 文档 8 条**（结构先定 / 表格不塔 / 数字可追溯 / 缺口显式 / 异议栏…）。

## 文档审美门（2026-10-20 建）

交付前跑 `python tools\docx_lint.py <docx>`（v2 · 12 类判据）：

| 组 | 判据 | 标准 | 级别 |
|---|---|---|---|
| 全局 | 正文主字号 | ≥10.5pt | P1 |
| 全局 | 行高 | 1.5–1.75（<1.4 过挤） | P1 |
| 全局 | 页边距 | 上下 ≥15mm（标准 25）/ 左右 ≥12mm（标准 20） | P1 |
| 全局 | 字体可信度 | A/B 级清单 | P1 |
| 层级 | 字号阶梯 | 标题/正文 ≥1.25× | P1 |
| 层级 | 标题层级 | 不得 H1→H3 跳级 | P1 |
| 段落 | 首行缩进 | 同一文档统一（中文惯例 2 字符） | P1 |
| 段落 | 段间距 | ≤3 种组合 | P1 |
| 段落 | 版式一致性 | 同样式内字号统一（手动格式化指纹） | P1 |
| 细节 | 全半角 | 中文后半角标点 ≥3 处报警 | P1 |
| 细节 | 文字颜色 | 非黑 ≤2 种 | P1/P2 |
| 细节 | 表格 | 表宽 ≤ 版心 / 表头加粗 / 表内字号统一 | P1/P2 |
| 细节 | 孤行 / 页眉脚 | 长文档建议开孤行控制 + 加页码 | P2 |

参数取自 `..\aesthetic-core\references\design-numbers.md` §二（文档栏）与 §六（行高）；
判断类走 `..\aesthetic-core\references\delivery-checklist.md` §E 8 条。
