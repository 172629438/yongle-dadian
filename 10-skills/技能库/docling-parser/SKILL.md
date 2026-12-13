---

name: docling-parser
description: 'IBM Docling 文档解析引擎：解析 PDF/DOCX/PPTX/XLSX/HTML/EPUB/图片/LaTeX/音频/Email 等 15+ 格式，表格提取准确率 97.9%，支持 OCR、公式、代码块、阅读顺序。用于高精度解析、表格提取、复杂 PDF 理解、论文结构化提取。'
default-enabled: true
---

# Docling — IBM 生产级文档解析引擎

[DoclIng](https://github.com/docling-project/docling)，IBM Research 出品，61K star，230 贡献者，MIT 协议，v2.101.0。

## 相比 data-extractor（unstructured）的升级

| data-extractor (14K star) | docling-parser (61K star) |
|---|---|
| 8种格式 | **15+种格式**（含EPUB/LaTeX/音频/Email/图片） |
| 基础表格检测 | **表格准确率97.9%**（DocLayNet基准，行业最高） |
| 基础OCR | OCR + **Visual Language Models** + 公式识别 + 阅读顺序检测 |
| 简单输出 | **结构化DoclingDocument**（保留语义层次）+ Markdown/JSON/HTML/WebVTT |
| 无框架集成 | **原生集成**LangChain/LlamaIndex/CrewAI/Haystack + MCP Server |

## 安装

```bash
pip install docling
```

## 使用

```python
from docling.document_converter import DocumentConverter

# 本地文件或URL
source = "document.pdf"
converter = DocumentConverter()
result = converter.convert(source)

# 输出Markdown
print(result.document.export_to_markdown())

# 输出JSON（含完整结构）
print(result.document.export_to_dict())
```

## 支持格式

| 格式 | 能力 |
|---|---|
| **PDF** | 布局检测 + 表格结构 + 公式(LaTeX) + 代码块 + 图片分类 + 阅读顺序 |
| **DOCX/PPTX/XLSX** | 完整结构保留 |
| **HTML** | 结构保留 + 表格 |
| **EPUB** | 电子书解析 |
| **图片** (PNG/TIFF/JPEG) | OCR + VLM 增强 |
| **音频** (WAV/MP3) | ASR 语音识别 |
| **LaTeX** | 源码解析 |
| **Email** (EML/MSG) | 邮件解析 |
| **纯文本/Markdown** | 直接读取 |

## 高级功能

### 表格理解
Docling 的表格提取在 DocLayNet 基准上达到 97.9% 准确率——目前开源最高。复杂合并单元格、跨页表格均能处理。

### 图表理解
将柱状图/饼图/折线图转换为表格数据、代码或详细描述。

### 化学分子式识别
识别复杂化学分子结构。

### MCP Server
```bash
docling-mcp
```
启动 MCP Server，任何支持 MCP 的 Agent 可直接调用 Docling 的文档解析能力。

## 策略选择

| 文档类型 | 推荐方式 |
|---|---|
| 纯文本PDF | 默认配置，速度快 |
| 含表格PDF | `DocumentConverter()` 自动启用表格检测 |
| 扫描件PDF | 自动OCR，首次使用下载模型 |
| 论文/学术 | 公式+代码块+图表全开 |
| 批量处理 | `DocumentConverter().convert_all([files])` |

## Gotchas

1. **首次使用会下载模型**。OCR和VLM模型约2-3GB，下载到 `~/.cache/docling/`。
2. **大文件注意内存**。上百页PDF建议分页或使用 `convert_all` 批量处理。
3. **表格自动检测不是100%**。97.9%是当前上限，极端复杂的合并单元格可能需人工校对。
4. **中文OCR**效果取决于底层模型。复杂中文排版建议配合 `languages=["zh"]` 参数。
5. **docling-parser 是解析引擎**，不负责"创建"文档（那是office-documents的活）。
