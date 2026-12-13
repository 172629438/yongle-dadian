# 依赖与环境 · huaban-image-crawler

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `pillow`（import 名是 `PIL`） | `pip install pillow`（或 `uv pip install pillow`） |
| `pillow` | `pip install pillow`（或 `uv pip install pillow`） |
| `pillow-heif` | `pip install pillow-heif`（或 `uv pip install pillow-heif`） |
| `pillow_heif` | `pip install pillow_heif`（或 `uv pip install pillow_heif`） |
| `playwright` | `pip install playwright`（或 `uv pip install playwright`） |
| `preflight` | `pip install preflight`（或 `uv pip install preflight`） |
| `requests` | `pip install requests`（或 `uv pip install requests`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import PIL"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `conda` | python | 需自行查找 | 需自行查找 | 需自行查找 |
| `playwright` | 浏览器自动化 | `pip install playwright && playwright install chromium` | `pip install playwright && playwright install chromium` | `pip install playwright && playwright install chromium` |

> 表里标「需自行查找」的 1 个工具没有标准包管理器命令，**本文件不假装知道**。查官方文档。

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `import: PIL`
- `import: pillow_heif`
- `import: playwright`
- `import: preflight`
- `import: requests`
- `SKILL.md pip install: playwright`
- `SKILL.md pip install: pillow-heif`
- `SKILL.md 安装语境/命令: conda`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
