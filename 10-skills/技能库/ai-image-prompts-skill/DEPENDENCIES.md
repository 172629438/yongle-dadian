# 依赖与环境 · ai-image-prompts-skill

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Node 包。** 缺了它脚本启动即失败。

## Node 包

| 包 | 装法 |
|---|---|
| `@types/node` | `npm i -g @types/node`（或项目内 `npm i @types/node`） |
| `dotenv` | `npm i -g dotenv`（或项目内 `npm i dotenv`） |
| `qs-esm` | `npm i -g qs-esm`（或项目内 `npm i qs-esm`） |
| `tsx` | `npm i -g tsx`（或项目内 `npm i tsx`） |
| `typescript` | `npm i -g typescript`（或项目内 `npm i typescript`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 判定依据（抓到的原文片段）

- `package.json: dotenv`
- `package.json: qs-esm`
- `package.json: @types/node`
- `package.json: tsx`
- `package.json: typescript`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
