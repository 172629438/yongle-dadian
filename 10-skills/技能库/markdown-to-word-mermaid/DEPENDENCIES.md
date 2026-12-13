# 依赖与环境 · markdown-to-word-mermaid

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `python-docx`（import 名是 `docx`） | `pip install python-docx`（或 `uv pip install python-docx`） |
| `lxml` | `pip install lxml`（或 `uv pip install lxml`） |
| `markdown_it` | `pip install markdown_it`（或 `uv pip install markdown_it`） |
| `markdown_to_word` | `pip install markdown_to_word`（或 `uv pip install markdown_to_word`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import docx"` 确认。

## Node 包

| 包 | 装法 |
|---|---|
| `./run/mermaid-cli` | `npm i -g ./run/mermaid-cli`（或项目内 `npm i ./run/mermaid-cli`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `convert` | 同 magick（ImageMagick 6 的旧名） | `winget install ImageMagick.ImageMagick` | `brew install imagemagick` | `sudo apt install imagemagick` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `import: docx`
- `import: lxml`
- `import: markdown_it`
- `import: markdown_to_word`
- `SKILL.md npm install: ./run/mermaid-cli`
- `SKILL.md 安装语境/命令: convert`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
