# 依赖与环境 · last30days-cn

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要服务凭据。** 缺了它会在第一次调用 API 时返回 401，前面所有步骤白做。

## Python 包

| 包 | 装法 |
|---|---|
| `jieba` | `pip install jieba`（或 `uv pip install jieba`） |
| `lib` | `pip install lib`（或 `uv pip install lib`） |
| `playwright` | `pip install playwright`（或 `uv pip install playwright`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import jieba"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `chromium` | 通常由 playwright 装，不必单独装 | `由 playwright 装` | `由 playwright 装` | `由 playwright 装` |
| `gh` | GitHub CLI | `winget install GitHub.cli` | `brew install gh` | `sudo apt install gh` |
| `playwright` | 浏览器自动化 | `pip install playwright && playwright install chromium` | `pip install playwright && playwright install chromium` | `pip install playwright && playwright install chromium` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 服务凭据

| 变量 | 服务 | 获取地址 |
|---|---|---|
| `BAIDU_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `GITHUB_TOKEN` | GitHub | Settings → Developer settings → Tokens |
| `TIKHUB_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `WECHAT_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `WEIBO_ACCESS_TOKEN` | 见 SKILL.md | 见 SKILL.md |

> 设置方式（当前终端有效）：
> - Windows PowerShell：`$env:BAIDU_API_KEY="你的key"`
> - macOS/Linux：`export BAIDU_API_KEY="你的key"`
>
> 要长期有效就写进系统环境变量或 `.env` 文件（**`.env` 不要提交到任何仓库**）。

## 判定依据（抓到的原文片段）

- `import: jieba`
- `import: lib`
- `import: playwright`
- `SKILL.md pip install: playwright`
- `SKILL.md 安装语境/命令: gh`
- `SKILL.md 安装语境/命令: playwright`
- `SKILL.md 安装语境/命令: chromium`
- `SKILL.md 提及库: playwright（浏览器自动化）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
