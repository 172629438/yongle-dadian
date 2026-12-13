# 依赖与环境 · hs-tunneling-pivoting

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要服务凭据。** 缺了它会在第一次调用 API 时返回 401，前面所有步骤白做。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `crackmapexec` | 已停更，用 netexec | `pip install netexec` | `pip install netexec` | `pip install netexec` |
| `proxychains` | 代理链 | `不可用（用 WSL）` | `brew install proxychains-ng` | `sudo apt install proxychains4` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 服务凭据

| 变量 | 服务 | 获取地址 |
|---|---|---|
| `SHARED_SECRET` | 见 SKILL.md | 见 SKILL.md |

> 设置方式（当前终端有效）：
> - Windows PowerShell：`$env:SHARED_SECRET="你的key"`
> - macOS/Linux：`export SHARED_SECRET="你的key"`
>
> 要长期有效就写进系统环境变量或 `.env` 文件（**`.env` 不要提交到任何仓库**）。

## 判定依据（抓到的原文片段）

- `SKILL.md 安装语境/命令: proxychains`
- `SKILL.md 安装语境/命令: crackmapexec`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
