# 依赖与环境 · ctf-forensics

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `matplotlib` | `pip install matplotlib`（或 `uv pip install matplotlib`） |
| `numpy` | `pip install numpy`（或 `uv pip install numpy`） |
| `scipy` | `pip install scipy`（或 `uv pip install scipy`） |
| `volatility3` | `pip install volatility3`（或 `uv pip install volatility3`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import matplotlib"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `adb` | Android 调试桥 | `装 Android Platform Tools` | `brew install --cask android-platform-tools` | `sudo apt install adb` |
| `apktool` | APK 解包重打包 | `从官网下 jar` | `brew install apktool` | `sudo apt install apktool` |
| `docker` | 容器 | `winget install Docker.DockerDesktop` | `brew install --cask docker` | `sudo apt install docker.io` |
| `ffmpeg` | 视频转码/抽帧 | `winget install Gyan.FFmpeg` | `brew install ffmpeg` | `sudo apt install ffmpeg` |
| `ffprobe` | 随 ffmpeg 一起安装 | `随 ffmpeg` | `随 ffmpeg` | `随 ffmpeg` |
| `hashcat` | GPU 破解 | `winget install Hashcat.Hashcat` | `brew install hashcat` | `sudo apt install hashcat` |
| `impacket` | 网络协议工具集 | `pip install impacket` | `pip install impacket` | `pip install impacket` |
| `john` | John the Ripper | `从官网下 Windows 版` | `brew install john` | `sudo apt install john` |
| `pdftotext` | PDF 取文本（poppler） | `scoop install poppler` | `brew install poppler` | `sudo apt install poppler-utils` |
| `tshark` | 命令行抓包 | `随 Wireshark` | `brew install wireshark` | `sudo apt install tshark` |
| `wireshark` | 抓包分析（tshark 命令行随附） | `winget install WiresharkFoundation.Wireshark` | `brew install --cask wireshark` | `sudo apt install wireshark` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md pip install: volatility3`
- `SKILL.md 行首命令: ffmpeg`
- `SKILL.md 安装语境/命令: ffprobe`
- `SKILL.md 行首命令: pdftotext`
- `SKILL.md 安装语境/命令: docker`
- `SKILL.md 安装语境/命令: apktool`
- `SKILL.md 安装语境/命令: adb`
- `SKILL.md 行首命令: hashcat`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
