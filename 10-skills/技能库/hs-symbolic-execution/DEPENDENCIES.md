# 依赖与环境 · hs-symbolic-execution

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Python 包。** 缺了它技能会直接报 ImportError，跑不起来。

## Python 包

| 包 | 装法 |
|---|---|
| `angr` | `pip install angr`（或 `uv pip install angr`） |
| `capstone` | `pip install capstone`（或 `uv pip install capstone`） |
| `keystone-engine` | `pip install keystone-engine`（或 `uv pip install keystone-engine`） |
| `unicorn` | `pip install unicorn`（或 `uv pip install unicorn`） |
| `z3-solver` | `pip install z3-solver`（或 `uv pip install z3-solver`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import angr"` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md pip install: angr`
- `SKILL.md pip install: z3-solver`
- `SKILL.md pip install: unicorn`
- `SKILL.md pip install: capstone`
- `SKILL.md pip install: keystone-engine`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
