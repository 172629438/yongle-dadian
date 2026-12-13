---
name: code-qc
description: Python代码质量全量审计。一键运行测试/导入/类型/静态分析/文档五阶段检查，输出 PASS/WARN/FAIL 判定。当用户需要"代码审计""质量检查""代码体检""QC"时触发。
default-enabled: true
---

# Code QC — Python 代码质量全量审计

## 五阶段审计流程

```
Phase 1: 测试套件
  pytest --cov + 覆盖率报告
  ↓
Phase 2: 导入完整性
  检查所有 import 是否可解析
  ↓
Phase 3: 静态分析
  ruff check（lint）+ ruff format（格式）
  ↓
Phase 4: 类型检查
  mypy --strict（或项目配置）
  ↓
Phase 5: 文档检查
  docstring 覆盖率 + README 完整性
  ↓
判定：PASS / WARN / FAIL
```

## 审计输出

```
# Code QC Report
**Date:** 2026-06-09
**Project:** load-curve-tool

## Phase 1: Tests — PASS ✅
Coverage: 72% (target: 70%)
245 tests passed, 0 failed

## Phase 2: Imports — PASS ✅
All imports resolved

## Phase 3: Static Analysis — WARN ⚠️
Ruff: 0 errors, 12 warnings
  - F841: unused variable 'temp' in line 847
  - SIM108: use ternary operator in line 1203

## Phase 4: Type Check — FAIL ❌
Mypy: 3 errors
  - error: Missing return type annotation (line 523)
  - error: Argument 1 has incompatible type (line 891)

## Phase 5: Docs — WARN ⚠️
Docstring coverage: 61% (target: 70%)
Missing docstrings: 23 functions

## Verdict: WARN ⚠️
Blocking: Type check failures (Phase 4)
Recommend: Fix 3 mypy errors before next release
```

## 审计配置

```toml
# .qc-config.yaml
project:
  name: load-curve-tool
  type: python
  src_dir: src/
  test_dir: tests/

thresholds:
  coverage: 70
  docstring_coverage: 70
  ruff_max_warnings: 20
  mypy_max_errors: 0  # 0 = fail on any error
```

## 使用方式

以下为等效 CLI 命令（原 `scripts/qc_run.py` 封装未随迁移，可自行封装）：

```bash
# 全量审计（测试 + lint + 类型检查）
pytest --cov --cov-report=term-missing && ruff check . && mypy .

# 仅检查变更文件
git diff --name-only HEAD | grep '\.py$' | xargs ruff check && mypy

# 保存覆盖率基线
pytest --cov --cov-report=json
cp coverage.json baseline-coverage.json

# 对比两次覆盖率
diff <(python -m json.tool baseline-coverage.json) <(python -m json.tool coverage.json)
```

> 提示：上述命令可自行封装为脚本以简化日常使用。

## Gotchas

1. **首次运行不要设太高的阈值。** 给现有代码设 50% 覆盖率起步，逐步提高到 70-80%。
2. **mypy strict 模式不一定适合所有项目。** 如果你的代码没有类型标注，先用 `--ignore-missing-imports` 模式。
3. **docstring 覆盖率不是目标。** 重点是关键函数有文档，不是每行都有注释。
