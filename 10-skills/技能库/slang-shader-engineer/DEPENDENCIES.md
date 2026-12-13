# 依赖与环境 · slang-shader-engineer

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要特定硬件。** 硬件不达标时能跑但会极慢，或直接 OOM。

## 硬件

- `CUDA`：需要 NVIDIA 显卡 + CUDA 运行时（用 nvidia-smi 确认驱动在位）

> 显卡不达标时的降级路径通常写在 SKILL.md 里；没写就是没有降级方案。
