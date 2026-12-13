# 依赖与环境 · ui-styling

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Node 包。** 缺了它脚本启动即失败。

## Python 包

| 包 | 装法 |
|---|---|
| `pytest` | `pip install pytest`（或 `uv pip install pytest`） |
| `shadcn_add` | `pip install shadcn_add`（或 `uv pip install shadcn_add`） |
| `tailwind_config_gen` | `pip install tailwind_config_gen`（或 `uv pip install tailwind_config_gen`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import pytest"` 确认。

## Node 包

| 包 | 装法 |
|---|---|
| `tailwindcss` | `npm i -g tailwindcss`（或项目内 `npm i tailwindcss`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 判定依据（抓到的原文片段）

- `import: pytest`
- `import: shadcn_add`
- `import: tailwind_config_gen`
- `SKILL.md npm install: tailwindcss`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
