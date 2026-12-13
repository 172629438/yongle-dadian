---
name: python-dev
description: "Python 项目标准化配置（uv/ruff/mypy/pytest/pre-commit）。触发：初始化Python项目/配置开发环境/标准化项目配置。"
default-enabled: true
---

# Python Dev — 项目标准化配置

## 一键生成标准 Python 项目骨架

```
my-project/
├── pyproject.toml          # ruff + mypy + pytest 配置
├── .pre-commit-config.yaml # pre-commit hooks
├── Justfile                # 常用命令（lint/test/format）
├── src/
│   └── __init__.py
├── tests/
│   └── __init__.py
└── README.md
```

## pyproject.toml 模板

```toml
[project]
name = "my-project"
version = "0.1.0"
requires-python = ">=3.12"

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP", "B", "C4", "SIM", "RUF"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"

[tool.mypy]
python_version = "3.12"
ignore_missing_imports = true
warn_return_any = true
warn_unused_configs = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = ["-v", "--strict-markers", "--cov=src", "--cov-report=term"]
```

## .pre-commit-config.yaml 模板

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.11.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks:
      - id: mypy
        args: [--ignore-missing-imports]
```

## Justfile 模板

```makefile
# 安装依赖
install:
    uv sync

# Lint 检查
lint:
    ruff check src/
    mypy src/

# 格式化
format:
    ruff format src/

# 运行测试
test:
    pytest -v

# 覆盖率报告
cov:
    pytest --cov=src --cov-report=html

# 全量检查
check: lint test
```

## 初始化命令

```bash
# 1. 创建虚拟环境
uv venv

# 2. 安装开发依赖
uv add --dev ruff mypy pytest pytest-cov pre-commit

# 3. 安装 pre-commit hooks
pre-commit install

# 4. 运行全量检查
ruff check src/ && mypy src/ && pytest
```

## 对大文件项目（2万行单文件）的调整

- mypy 加 `--ignore-missing-imports`（避免第三方库报错淹没真实问题）
- ruff 首次运行用 `--fix` 自动修复大部分格式问题
- 分阶段推进：先 ruff → 再 mypy → 最后 pytest
- 类型标注不要求全覆盖，优先核心函数

## Gotchas

1. **不要一次性加所有规则。** ruff 700+ 规则全部打开会报几千条。先开 `E/F/I/N/W`，逐步加 `B/C4/SIM`。
2. **mypy 对 numpy/pandas 代码支持有限。** 负荷曲线工具如果有大量 numpy 操作，mypy 可能报很多 false positive。加 `# type: ignore` 注释。
3. **pre-commit 首次运行可能很慢。** mypy 首次全量检查可能需要几分钟。之后增量检查很快。
