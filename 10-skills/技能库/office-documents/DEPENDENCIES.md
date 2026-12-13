# 依赖与环境 · office-documents

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Python 包。** 缺了它技能会直接报 ImportError，跑不起来。

## Python 包

| 包 | 装法 |
|---|---|
| `pillow`（import 名是 `PIL`） | `pip install pillow`（或 `uv pip install pillow`） |
| `python-docx`（import 名是 `docx`） | `pip install python-docx`（或 `uv pip install python-docx`） |
| `extract_form_field_info` | `pip install extract_form_field_info`（或 `uv pip install extract_form_field_info`） |
| `markitdown` | `pip install markitdown`（或 `uv pip install markitdown`） |
| `office_common` | `pip install office_common`（或 `uv pip install office_common`） |
| `openpyxl` | `pip install openpyxl`（或 `uv pip install openpyxl`） |
| `pdf2image` | `pip install pdf2image`（或 `uv pip install pdf2image`） |
| `pdfplumber` | `pip install pdfplumber`（或 `uv pip install pdfplumber`） |
| `python-pptx`（import 名是 `pptx`） | `pip install python-pptx`（或 `uv pip install python-pptx`） |
| `pypdf` | `pip install pypdf`（或 `uv pip install pypdf`） |
| `python-docx` | `pip install python-docx`（或 `uv pip install python-docx`） |
| `python-pptx` | `pip install python-pptx`（或 `uv pip install python-pptx`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import PIL"` 确认。

## 判定依据（抓到的原文片段）

- `import: PIL`
- `import: docx`
- `import: extract_form_field_info`
- `import: markitdown`
- `import: office_common`
- `import: openpyxl`
- `import: pdf2image`
- `import: pdfplumber`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
