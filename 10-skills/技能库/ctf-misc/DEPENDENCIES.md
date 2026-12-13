# 依赖与环境 · ctf-misc

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `pillow`（import 名是 `PIL`） | `pip install pillow`（或 `uv pip install pillow`） |
| `cryptography` | `pip install cryptography`（或 `uv pip install cryptography`） |
| `numpy` | `pip install numpy`（或 `uv pip install numpy`） |
| `requests` | `pip install requests`（或 `uv pip install requests`） |
| `z3-solver` | `pip install z3-solver`（或 `uv pip install z3-solver`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import PIL"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `docker` | 容器 | `winget install Docker.DockerDesktop` | `brew install --cask docker` | `sudo apt install docker.io` |
| `ffmpeg` | 视频转码/抽帧 | `winget install Gyan.FFmpeg` | `brew install ffmpeg` | `sudo apt install ffmpeg` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md pip install: z3-solver`
- `SKILL.md 安装语境/命令: ffmpeg`
- `SKILL.md 安装语境/命令: docker`
- `SKILL.md import/安装: numpy（数值）`
- `SKILL.md import/安装: PIL（图像）`
- `SKILL.md import/安装: requests（HTTP）`
- `SKILL.md 提及库: cryptography（加密）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
