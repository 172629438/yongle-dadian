# 依赖与环境 · ctf-crypto

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `coppersmith` | `pip install coppersmith`（或 `uv pip install coppersmith`） |
| `cryptography` | `pip install cryptography`（或 `uv pip install cryptography`） |
| `pycryptodome` | `pip install pycryptodome`（或 `uv pip install pycryptodome`） |
| `sympy` | `pip install sympy`（或 `uv pip install sympy`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import coppersmith"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `hashcat` | GPU 破解 | `winget install Hashcat.Hashcat` | `brew install hashcat` | `sudo apt install hashcat` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md pip install: pycryptodome`
- `SKILL.md pip install: coppersmith`
- `SKILL.md pip install: coppersmith`
- `SKILL.md 安装语境/命令: hashcat`
- `SKILL.md 提及库: sympy（符号计算）`
- `SKILL.md 提及库: cryptography（加密）`
- `SKILL.md 提及库: pycryptodome（加密）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
