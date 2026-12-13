# 依赖与环境 · offensive-bug-identification

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要特定硬件。** 硬件不达标时能跑但会极慢，或直接 OOM。

## Python 包

| 包 | 装法 |
|---|---|
| `transformers` | `pip install transformers`（或 `uv pip install transformers`） |

> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c "import transformers"` 确认。

## 硬件

- `VRAM`：需要足够显存；具体下限看 SKILL.md 里写的数值，没写就按 8 GB 估

> 显卡不达标时的降级路径通常写在 SKILL.md 里；没写就是没有降级方案。

## 判定依据（抓到的原文片段）

- `SKILL.md import/安装: transformers（模型）`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
