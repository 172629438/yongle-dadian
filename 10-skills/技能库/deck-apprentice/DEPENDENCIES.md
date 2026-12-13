# 依赖与环境 · deck-apprentice

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `pillow`（import 名是 `PIL`） | `pip install pillow`（或 `uv pip install pillow`） |
| `dissect` | `pip install dissect`（或 `uv pip install dissect`） |
| `pymupdf`（import 名是 `fitz`） | `pip install pymupdf`（或 `uv pip install pymupdf`） |
| `lxml` | `pip install lxml`（或 `uv pip install lxml`） |
| `numpy` | `pip install numpy`（或 `uv pip install numpy`） |
| `python-pptx`（import 名是 `pptx`） | `pip install python-pptx`（或 `uv pip install python-pptx`） |
| `pptx_render` | `pip install pptx_render`（或 `uv pip install pptx_render`） |
| `probe_ooxml` | `pip install probe_ooxml`（或 `uv pip install probe_ooxml`） |
| `probe_vision` | `pip install probe_vision`（或 `uv pip install probe_vision`） |
| `python-pptx` | `pip install python-pptx`（或 `uv pip install python-pptx`） |
| `render` | `pip install render`（或 `uv pip install render`） |
| `slim` | `pip install slim`（或 `uv pip install slim`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import PIL"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `soffice` | Office 转 PDF/渲染 | `winget install TheDocumentFoundation.LibreOffice` | `brew install --cask libreoffice` | `sudo apt install libreoffice` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `import: PIL`
- `import: dissect`
- `import: fitz`
- `import: lxml`
- `import: numpy`
- `import: pptx`
- `import: pptx_render`
- `import: probe_ooxml`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
