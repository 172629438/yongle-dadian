# 依赖与环境 · ultramath

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `pillow`（import 名是 `PIL`） | `pip install pillow`（或 `uv pip install pillow`） |
| `PyPDF2` | `pip install PyPDF2`（或 `uv pip install PyPDF2`） |
| `pymupdf`（import 名是 `fitz`） | `pip install pymupdf`（或 `uv pip install pymupdf`） |
| `matplotlib` | `pip install matplotlib`（或 `uv pip install matplotlib`） |
| `numpy` | `pip install numpy`（或 `uv pip install numpy`） |
| `pdfplumber` | `pip install pdfplumber`（或 `uv pip install pdfplumber`） |
| `review_loop` | `pip install review_loop`（或 `uv pip install review_loop`） |
| `seaborn` | `pip install seaborn`（或 `uv pip install seaborn`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import PIL"` 确认。

## Node 包

| 包 | 装法 |
|---|---|
| `@deepseek-ai/cordis` | `npm i -g @deepseek-ai/cordis`（或项目内 `npm i @deepseek-ai/cordis`） |
| `schemastery` | `npm i -g schemastery`（或项目内 `npm i schemastery`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `xelatex` | LaTeX 排版 | `winget install MiKTeX.MiKTeX` | `brew install --cask mactex` | `sudo apt install texlive-xetex` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `package.json: schemastery`
- `package.json: @deepseek-ai/cordis`
- `import: PIL`
- `import: PyPDF2`
- `import: fitz`
- `import: numpy`
- `import: pdfplumber`
- `import: review_loop`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
