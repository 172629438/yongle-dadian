# 依赖与环境 · upstash-redis

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要服务凭据。** 缺了它会在第一次调用 API 时返回 401，前面所有步骤白做。

## Node 包

| 包 | 装法 |
|---|---|
| `@upstash/redis` | `npm i -g @upstash/redis`（或项目内 `npm i @upstash/redis`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 服务凭据

| 变量 | 服务 | 获取地址 |
|---|---|---|
| `UPSTASH_REDIS_REST_TOKEN` | 见 SKILL.md | 见 SKILL.md |

> 设置方式（当前终端有效）：
> - Windows PowerShell：`$env:UPSTASH_REDIS_REST_TOKEN="你的key"`
> - macOS/Linux：`export UPSTASH_REDIS_REST_TOKEN="你的key"`
>
> 要长期有效就写进系统环境变量或 `.env` 文件（**`.env` 不要提交到任何仓库**）。

## 判定依据（抓到的原文片段）

- `SKILL.md npm install: @upstash/redis`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
