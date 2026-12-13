# 依赖与环境 · rag-workspace

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要服务凭据。** 缺了它会在第一次调用 API 时返回 401，前面所有步骤白做。

## Python 包

| 包 | 装法 |
|---|---|
| `chromadb` | `pip install chromadb`（或 `uv pip install chromadb`） |
| `numpy` | `pip install numpy`（或 `uv pip install numpy`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import chromadb"` 确认。

## 服务凭据

| 变量 | 服务 | 获取地址 |
|---|---|---|
| `DEEPSEEK` | 见 SKILL.md | 见 SKILL.md |
| `DEEPSEEK_API_KEY` | DeepSeek | https://platform.deepseek.com |

> 设置方式（当前终端有效）：
> - Windows PowerShell：`$env:DEEPSEEK="你的key"`
> - macOS/Linux：`export DEEPSEEK="你的key"`
>
> 要长期有效就写进系统环境变量或 `.env` 文件（**`.env` 不要提交到任何仓库**）。

## 判定依据（抓到的原文片段）

- `SKILL.md pip install: chromadb`
- `SKILL.md import/安装: numpy（数值）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
