# 依赖与环境 · arize-ai-provider-integration

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要服务凭据。** 缺了它会在第一次调用 API 时返回 401，前面所有步骤白做。

## 服务凭据

| 变量 | 服务 | 获取地址 |
|---|---|---|
| `ANTHROPIC` | 见 SKILL.md | 见 SKILL.md |
| `ANTHROPIC_API_KEY` | Anthropic | https://console.anthropic.com |
| `ARIZE_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `AZURE_OPENAI_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `CURSOR_TOKEN` | 见 SKILL.md | 见 SKILL.md |
| `CUSTOM_LLM_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `GEMINI` | Google Gemini | https://aistudio.google.com |
| `GEMINI_API_KEY` | Google Gemini | https://aistudio.google.com |
| `NVIDIA_API_KEY` | 见 SKILL.md | 见 SKILL.md |
| `OPENAI` | 见 SKILL.md | 见 SKILL.md |
| `OPENAI_API_KEY` | OpenAI | https://platform.openai.com |

> 设置方式（当前终端有效）：
> - Windows PowerShell：`$env:ANTHROPIC="你的key"`
> - macOS/Linux：`export ANTHROPIC="你的key"`
>
> 要长期有效就写进系统环境变量或 `.env` 文件（**`.env` 不要提交到任何仓库**）。
