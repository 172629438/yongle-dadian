# 依赖与环境 · python-dataviz

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Python 包。** 缺了它技能会直接报 ImportError，跑不起来。

## Python 包

| 包 | 装法 |
|---|---|
| `matplotlib` | `pip install matplotlib`（或 `uv pip install matplotlib`） |
| `pandas` | `pip install pandas`（或 `uv pip install pandas`） |
| `seaborn` | `pip install seaborn`（或 `uv pip install seaborn`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import matplotlib"` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md pip install: seaborn`
- `SKILL.md import/安装: pandas（数据处理）`
- `SKILL.md 提及库: matplotlib（绘图）`
- `SKILL.md 提及库: seaborn（统计图）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
