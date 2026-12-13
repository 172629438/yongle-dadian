# 依赖与环境 · minimax-pdf

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `matplotlib` | `pip install matplotlib`（或 `uv pip install matplotlib`） |
| `numpy` | `pip install numpy`（或 `uv pip install numpy`） |
| `playwright` | `pip install playwright`（或 `uv pip install playwright`） |
| `pypdf` | `pip install pypdf`（或 `uv pip install pypdf`） |
| `reportlab` | `pip install reportlab`（或 `uv pip install reportlab`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import matplotlib"` 确认。

## Node 包

| 包 | 装法 |
|---|---|
| `playwright` | `npm i -g playwright`（或项目内 `npm i playwright`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `chromium` | 通常由 playwright 装，不必单独装 | `由 playwright 装` | `由 playwright 装` | `由 playwright 装` |
| `playwright` | 浏览器自动化 | `pip install playwright && playwright install chromium` | `pip install playwright && playwright install chromium` | `pip install playwright && playwright install chromium` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `import: matplotlib`
- `import: numpy`
- `import: pypdf`
- `import: reportlab`
- `SKILL.md pip install: reportlab`
- `SKILL.md pip install: pypdf`
- `SKILL.md npm install: playwright`
- `SKILL.md 安装语境/命令: playwright`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
