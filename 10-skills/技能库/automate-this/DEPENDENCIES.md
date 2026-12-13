# 依赖与环境 · automate-this

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `openai-whisper` | `pip install openai-whisper`（或 `uv pip install openai-whisper`） |
| `openpyxl` | `pip install openpyxl`（或 `uv pip install openpyxl`） |
| `playwright` | `pip install playwright`（或 `uv pip install playwright`） |
| `selenium` | `pip install selenium`（或 `uv pip install selenium`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import openai-whisper"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `ffmpeg` | 视频转码/抽帧 | `winget install Gyan.FFmpeg` | `brew install ffmpeg` | `sudo apt install ffmpeg` |
| `ffprobe` | 随 ffmpeg 一起安装 | `随 ffmpeg` | `随 ffmpeg` | `随 ffmpeg` |
| `playwright` | 浏览器自动化 | `pip install playwright && playwright install chromium` | `pip install playwright && playwright install chromium` | `pip install playwright && playwright install chromium` |
| `selenium` | 浏览器自动化 | `pip install selenium` | `pip install selenium` | `pip install selenium` |
| `whisper` | 语音转写 | `pip install openai-whisper` | `pip install openai-whisper` | `pip install openai-whisper` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md pip install: openai-whisper`
- `SKILL.md pip install: openai-whisper`
- `SKILL.md 行首命令: ffmpeg`
- `SKILL.md 行首命令: ffprobe`
- `SKILL.md 安装语境/命令: playwright`
- `SKILL.md 安装语境/命令: selenium`
- `SKILL.md 行首命令: whisper`
- `SKILL.md 提及库: openpyxl（Excel）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
