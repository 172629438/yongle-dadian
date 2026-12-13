# 依赖与环境 · azure-static-web-apps

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要服务凭据。** 缺了它会在第一次调用 API 时返回 401，前面所有步骤白做。

## Node 包

| 包 | 装法 |
|---|---|
| `@azure/static-web-apps-cli` | `npm i -g @azure/static-web-apps-cli`（或项目内 `npm i @azure/static-web-apps-cli`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 服务凭据

| 变量 | 服务 | 获取地址 |
|---|---|---|
| `AZURE_STATIC_WEB_APPS_API_TOKEN` | 见 SKILL.md | 见 SKILL.md |
| `GITHUB_TOKEN` | GitHub | Settings → Developer settings → Tokens |
| `SWA_CLI_DEPLOYMENT_TOKEN` | 见 SKILL.md | 见 SKILL.md |

> 设置方式（当前终端有效）：
> - Windows PowerShell：`$env:AZURE_STATIC_WEB_APPS_API_TOKEN="你的key"`
> - macOS/Linux：`export AZURE_STATIC_WEB_APPS_API_TOKEN="你的key"`
>
> 要长期有效就写进系统环境变量或 `.env` 文件（**`.env` 不要提交到任何仓库**）。

## 判定依据（抓到的原文片段）

- `SKILL.md npm install: @azure/static-web-apps-cli`
- `SKILL.md npm install: @azure/static-web-apps-cli`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
