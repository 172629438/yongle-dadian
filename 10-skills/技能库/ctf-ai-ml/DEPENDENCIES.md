# 依赖与环境 · ctf-ai-ml

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要 Python 包。** 缺了它技能会直接报 ImportError，跑不起来。

## Python 包

| 包 | 装法 |
|---|---|
| `pillow`（import 名是 `PIL`） | `pip install pillow`（或 `uv pip install pillow`） |
| `numpy` | `pip install numpy`（或 `uv pip install numpy`） |
| `scipy` | `pip install scipy`（或 `uv pip install scipy`） |
| `torch` | `pip install torch`（或 `uv pip install torch`） |
| `transformers` | `pip install transformers`（或 `uv pip install transformers`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import PIL"` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md pip install: torch`
- `SKILL.md import/安装: numpy（数值）`
- `SKILL.md import/安装: scipy（科学计算）`
- `SKILL.md import/安装: PIL（图像）`
- `SKILL.md 提及库: torch（深度学习）`
- `SKILL.md import/安装: transformers（模型）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
