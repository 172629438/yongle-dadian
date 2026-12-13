# 依赖与环境 · bilibili-learner

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `faster-whisper` | `pip install faster-whisper`（或 `uv pip install faster-whisper`） |
| `faster_whisper` | `pip install faster_whisper`（或 `uv pip install faster_whisper`） |
| `python-docx` | `pip install python-docx`（或 `uv pip install python-docx`） |
| `requests` | `pip install requests`（或 `uv pip install requests`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import faster-whisper"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `whisper` | 语音转写 | `pip install openai-whisper` | `pip install openai-whisper` | `pip install openai-whisper` |
| `yt-dlp` | 视频下载 | `winget install yt-dlp.yt-dlp` | `brew install yt-dlp` | `pip install yt-dlp` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `import: faster_whisper`
- `import: requests`
- `SKILL.md 行首命令: yt-dlp`
- `SKILL.md 行首命令: whisper`
- `SKILL.md 提及库: python-docx（DOCX）`
- `SKILL.md import/安装: requests（HTTP）`
- `SKILL.md 提及库: faster-whisper（语音转写）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
