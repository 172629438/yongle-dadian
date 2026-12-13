# 依赖与环境 · financial-statement-analyzer

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `python-docx`（import 名是 `docx`） | `pip install python-docx`（或 `uv pip install python-docx`） |
| `pymupdf`（import 名是 `fitz`） | `pip install pymupdf`（或 `uv pip install pymupdf`） |
| `fontTools` | `pip install fontTools`（或 `uv pip install fontTools`） |
| `openpyxl` | `pip install openpyxl`（或 `uv pip install openpyxl`） |
| `python-docx` | `pip install python-docx`（或 `uv pip install python-docx`） |
| `pywin32`（import 名是 `pythoncom`） | `pip install pywin32`（或 `uv pip install pywin32`） |
| `pywin32`（import 名是 `win32com`） | `pip install pywin32`（或 `uv pip install pywin32`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import docx"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `soffice` | Office 转 PDF/渲染 | `winget install TheDocumentFoundation.LibreOffice` | `brew install --cask libreoffice` | `sudo apt install libreoffice` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `import: docx`
- `import: fitz`
- `import: fontTools`
- `import: openpyxl`
- `import: pythoncom`
- `import: win32com`
- `SKILL.md 行首命令: soffice`
- `SKILL.md 提及库: python-docx（DOCX）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
