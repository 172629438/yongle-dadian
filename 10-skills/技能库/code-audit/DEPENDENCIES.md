# 依赖与环境 · code-audit

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `semgrep` |  | 需自行查找 | 需自行查找 | 需自行查找 |
| `codeql` |  | 需自行查找 | 需自行查找 | 需自行查找 |
| `bandit` |  | 需自行查找 | 需自行查找 | 需自行查找 |

> 表里标「需自行查找」的 3 个工具没有标准包管理器命令，**本文件不假装知道**。查官方文档。

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `读库复核 2026-12-15：正文要自行装 Semgrep、CodeQL、Bandit 等扫描器`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
