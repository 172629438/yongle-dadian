# 依赖与环境 · markstream-install

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Node 包。** 缺了它脚本启动即失败。

## Node 包

| 包 | 装法 |
|---|---|
| `markstream-angular` | `npm i -g markstream-angular`（或项目内 `npm i markstream-angular`） |
| `markstream-react` | `npm i -g markstream-react`（或项目内 `npm i markstream-react`） |
| `markstream-svelte` | `npm i -g markstream-svelte`（或项目内 `npm i markstream-svelte`） |
| `markstream-vue` | `npm i -g markstream-vue`（或项目内 `npm i markstream-vue`） |
| `markstream-vue2` | `npm i -g markstream-vue2`（或项目内 `npm i markstream-vue2`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 判定依据（抓到的原文片段）

- `SKILL.md npm install: markstream-vue`
- `SKILL.md npm install: markstream-react`
- `SKILL.md npm install: markstream-svelte`
- `SKILL.md npm install: markstream-angular`
- `SKILL.md npm install: markstream-vue2`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
