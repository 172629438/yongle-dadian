# 依赖与环境 · offensive-wpa-enterprise

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `hashcat` | GPU 破解 | `winget install Hashcat.Hashcat` | `brew install hashcat` | `sudo apt install hashcat` |
| `wireshark` | 抓包分析（tshark 命令行随附） | `winget install WiresharkFoundation.Wireshark` | `brew install --cask wireshark` | `sudo apt install wireshark` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md 行首命令: hashcat`
- `SKILL.md 行首命令: wireshark`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
