# 依赖与环境 · sql-server-table-reconciliation

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Python 包。** 缺了它技能会直接报 ImportError，跑不起来。

## Python 包

| 包 | 装法 |
|---|---|
| `mssql-python` | `pip install mssql-python`（或 `uv pip install mssql-python`） |
| `mssql_python` | `pip install mssql_python`（或 `uv pip install mssql_python`） |
| `pandas` | `pip install pandas`（或 `uv pip install pandas`） |
| `pyarrow` | `pip install pyarrow`（或 `uv pip install pyarrow`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import mssql-python"` 确认。

## 判定依据（抓到的原文片段）

- `import: mssql_python`
- `import: pandas`
- `import: pyarrow`
- `SKILL.md pip install: mssql-python`
- `SKILL.md import/安装: pandas（数据处理）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
