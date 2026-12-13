# 依赖与环境 · ctf-web

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `httpx` | `pip install httpx`（或 `uv pip install httpx`） |
| `requests` | `pip install requests`（或 `uv pip install requests`） |
| `sqlmap` | `pip install sqlmap`（或 `uv pip install sqlmap`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import httpx"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `hashcat` | GPU 破解 | `winget install Hashcat.Hashcat` | `brew install hashcat` | `sudo apt install hashcat` |
| `sqlmap` | SQL 注入检测 | `pip install sqlmap` | `pip install sqlmap` | `pip install sqlmap` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `import: httpx`
- `import: requests`
- `SKILL.md pip install: sqlmap`
- `SKILL.md 安装语境/命令: sqlmap`
- `SKILL.md 安装语境/命令: hashcat`
- `SKILL.md import/安装: requests（HTTP）`
- `SKILL.md 提及库: httpx（HTTP）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
