# 依赖与环境 · reverse-engineering

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Python 包

| 包 | 装法 |
|---|---|
| `ida_funcs` | `pip install ida_funcs`（或 `uv pip install ida_funcs`） |
| `ida_hexrays` | `pip install ida_hexrays`（或 `uv pip install ida_hexrays`） |
| `ida_idaapi` | `pip install ida_idaapi`（或 `uv pip install ida_idaapi`） |
| `ida_kernwin` | `pip install ida_kernwin`（或 `uv pip install ida_kernwin`） |
| `ida_nalt` | `pip install ida_nalt`（或 `uv pip install ida_nalt`） |
| `idaapi` | `pip install idaapi`（或 `uv pip install idaapi`） |
| `idautils` | `pip install idautils`（或 `uv pip install idautils`） |
| `idc` | `pip install idc`（或 `uv pip install idc`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import ida_funcs"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `apktool` | APK 解包重打包 | `从官网下 jar` | `brew install apktool` | `sudo apt install apktool` |
| `jadx` | APK 反编译 | `从 GitHub 下 zip 解压` | `brew install jadx` | `从 GitHub 下 zip 解压` |
| `mitmproxy` | 中间人代理 | `pip install mitmproxy` | `pip install mitmproxy` | `pip install mitmproxy` |
| `radare2` | 逆向框架 | `从 GitHub 下 release` | `brew install radare2` | `git clone 后 ./install.sh` |
| `tcpdump` | 抓包 | `需 Npcap（随 Wireshark）` | `系统自带` | `sudo apt install tcpdump` |
| `tshark` | 命令行抓包 | `随 Wireshark` | `brew install wireshark` | `sudo apt install tshark` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `import: ida_funcs`
- `import: ida_hexrays`
- `import: ida_idaapi`
- `import: ida_kernwin`
- `import: ida_nalt`
- `import: idaapi`
- `import: idautils`
- `import: idc`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
