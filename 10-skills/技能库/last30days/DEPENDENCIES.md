# 依赖与环境 · last30days

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要服务凭据。** 缺了它会在第一次调用 API 时返回 401，前面所有步骤白做。

## Python 包

| 包 | 装法 |
|---|---|
| `jieba` | `pip install jieba`（或 `uv pip install jieba`） |
| `lib` | `pip install lib`（或 `uv pip install lib`） |
| `store` | `pip install store`（或 `uv pip install store`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import jieba"` 确认。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `yt-dlp` | 视频下载 | `winget install yt-dlp.yt-dlp` | `brew install yt-dlp` | `pip install yt-dlp` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 服务凭据

| 变量 | 服务 | 获取地址 |
|---|---|---|
| `APIFY_API_TOKEN` | 见 SKILL.md | 见 SKILL.md |
| `AUTH_TOKEN` | 见 SKILL.md | 见 SKILL.md |
| `BRAVE` | 见 SKILL.md | 见 SKILL.md |
| `BRAVE_API_KEY` | Brave 搜索 | https://brave.com/search/api |
| `DEEPLINE_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `OPENAI` | 见 SKILL.md | 见 SKILL.md |
| `OPENAI_API_KEY` | OpenAI | https://platform.openai.com |
| `OPENROUTER_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `PARALLEL_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `PERPLEXITY_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `SCRAPECREATORS_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `TRUTHSOCIAL_TOKEN` | 见 SKILL.md | 见 SKILL.md |
| `XAI_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `X_BEARER_TOKEN` | 见 SKILL.md | 见 SKILL.md |

> 设置方式（当前终端有效）：
> - Windows PowerShell：`$env:APIFY_API_TOKEN="你的key"`
> - macOS/Linux：`export APIFY_API_TOKEN="你的key"`
>
> 要长期有效就写进系统环境变量或 `.env` 文件（**`.env` 不要提交到任何仓库**）。

## 判定依据（抓到的原文片段）

- `import: jieba`
- `import: lib`
- `import: store`
- `SKILL.md 安装语境/命令: yt-dlp`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
