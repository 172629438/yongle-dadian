# 依赖与环境 · ppt-agent-akxan

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Python 包。** 缺了它技能会直接报 ImportError，跑不起来。

## Python 包

| 包 | 装法 |
|---|---|
| `pillow`（import 名是 `PIL`） | `pip install pillow`（或 `uv pip install pillow`） |
| `lxml` | `pip install lxml`（或 `uv pip install lxml`） |
| `planning_validator` | `pip install planning_validator`（或 `uv pip install planning_validator`） |
| `python-pptx`（import 名是 `pptx`） | `pip install python-pptx`（或 `uv pip install python-pptx`） |
| `prompt_harness` | `pip install prompt_harness`（或 `uv pip install prompt_harness`） |
| `python-pptx` | `pip install python-pptx`（或 `uv pip install python-pptx`） |
| `workflow_versions` | `pip install workflow_versions`（或 `uv pip install workflow_versions`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import PIL"` 确认。

## 判定依据（抓到的原文片段）

- `import: PIL`
- `import: lxml`
- `import: planning_validator`
- `import: pptx`
- `import: prompt_harness`
- `import: workflow_versions`
- `SKILL.md pip install: python-pptx`
- `SKILL.md 提及库: python-pptx（PPTX）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
