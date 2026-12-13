# 依赖与环境 · frontend-dev

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要服务凭据。** 缺了它会在第一次调用 API 时返回 401，前面所有步骤白做。

## Python 包

| 包 | 装法 |
|---|---|
| `requests` | `pip install requests`（或 `uv pip install requests`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import requests"` 确认。

## Node 包

| 包 | 装法 |
|---|---|
| `framer-motion` | `npm i -g framer-motion`（或项目内 `npm i framer-motion`） |
| `gsap` | `npm i -g gsap`（或项目内 `npm i gsap`） |
| `lottie-react` | `npm i -g lottie-react`（或项目内 `npm i lottie-react`） |
| `three` | `npm i -g three`（或项目内 `npm i three`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 服务凭据

| 变量 | 服务 | 获取地址 |
|---|---|---|
| `MINIMAX_API_KEY` | MiniMax | https://platform.minimaxi.com |

> 设置方式（当前终端有效）：
> - Windows PowerShell：`$env:MINIMAX_API_KEY="你的key"`
> - macOS/Linux：`export MINIMAX_API_KEY="你的key"`
>
> 要长期有效就写进系统环境变量或 `.env` 文件（**`.env` 不要提交到任何仓库**）。

## 判定依据（抓到的原文片段）

- `import: requests`
- `SKILL.md npm install: framer-motion`
- `SKILL.md npm install: gsap`
- `SKILL.md npm install: lottie-react`
- `SKILL.md npm install: three`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
