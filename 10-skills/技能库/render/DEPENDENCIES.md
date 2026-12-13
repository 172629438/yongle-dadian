# 依赖与环境 · render

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要特定硬件。** 硬件不达标时能跑但会极慢，或直接 OOM。

## Python 包

| 包 | 装法 |
|---|---|
| `build123d` | `pip install build123d`（或 `uv pip install build123d`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import build123d"` 确认。

## 硬件

- `CUDA`：需要 NVIDIA 显卡 + CUDA 运行时（用 nvidia-smi 确认驱动在位）

> 显卡不达标时的降级路径通常写在 SKILL.md 里；没写就是没有降级方案。

## 判定依据（抓到的原文片段）

- `SKILL.md 提及库: build123d（CAD 建模）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
