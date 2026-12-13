# 依赖与环境 · hs-ssl-pinning-bypass

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `reflutter` | `pip install reflutter`（或 `uv pip install reflutter`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import reflutter"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `adb` | Android 调试桥 | `装 Android Platform Tools` | `brew install --cask android-platform-tools` | `sudo apt install adb` |
| `apktool` | APK 解包重打包 | `从官网下 jar` | `brew install apktool` | `sudo apt install apktool` |
| `frida` | 运行时 hook | `pip install frida-tools` | `pip install frida-tools` | `pip install frida-tools` |
| `jadx` | APK 反编译 | `从 GitHub 下 zip 解压` | `brew install jadx` | `从 GitHub 下 zip 解压` |
| `mitmproxy` | 中间人代理 | `pip install mitmproxy` | `pip install mitmproxy` | `pip install mitmproxy` |
| `responder` | LLMNR/NBT-NS 投毒 | `不可用（用 WSL）` | `不支持` | `git clone 后运行` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md pip install: reflutter`
- `SKILL.md 行首命令: frida`
- `SKILL.md 行首命令: jadx`
- `SKILL.md 行首命令: apktool`
- `SKILL.md 行首命令: adb`
- `SKILL.md 安装语境/命令: mitmproxy`
- `SKILL.md 安装语境/命令: responder`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
