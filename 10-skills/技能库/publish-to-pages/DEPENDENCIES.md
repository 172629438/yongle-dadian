# 依赖与环境 · publish-to-pages

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `python-pptx`（import 名是 `pptx`） | `pip install python-pptx`（或 `uv pip install python-pptx`） |
| `python-pptx` | `pip install python-pptx`（或 `uv pip install python-pptx`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import pptx"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `gh` | GitHub CLI | `winget install GitHub.cli` | `brew install gh` | `sudo apt install gh` |
| `pdftoppm` | PDF 转图（poppler） | `scoop install poppler` | `brew install poppler` | `sudo apt install poppler-utils` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `import: pptx`
- `SKILL.md pip install: python-pptx`
- `SKILL.md pip install: python-pptx`
- `SKILL.md 安装语境/命令: pdftoppm`
- `SKILL.md 安装语境/命令: gh`
- `SKILL.md 提及库: python-pptx（PPTX）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
