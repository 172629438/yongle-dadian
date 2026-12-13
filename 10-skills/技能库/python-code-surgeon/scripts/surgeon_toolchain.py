#!/usr/bin/env python3
"""Phase 2: 工具链现代化引擎。检测并生成/修复 pyproject.toml，安装 uv + ruff + ty + pytest。"""

import os
import sys
import json
import shutil
import subprocess
import argparse
from pathlib import Path
from typing import Optional


TOOLCHAIN_TOOLS = {
    "uv": {"check_cmd": "uv --version", "install_cmd": "powershell -Command \"irm https://astral.sh/uv/install.ps1 | iex\"" if sys.platform == "win32" else "curl -LsSf https://astral.sh/uv/install.sh | sh"},
    "ruff": {"check_cmd": "uv run ruff --version", "install_cmd": "uv add --dev ruff"},
    "ty": {"check_cmd": "uv run ty --version", "install_cmd": "uv add --dev ty"},
    "pytest": {"check_cmd": "uv run pytest --version", "install_cmd": "uv add --dev pytest pytest-cov"},
}

PYPROJECT_TEMPLATE = """[project]
name = "{project_name}"
version = "0.1.0"
description = "{description}"
requires-python = ">=3.9"
dependencies = [
{existing_deps}
]

[project.optional-dependencies]
dev = [
    "ruff>=0.5.0",
    "ty>=0.1.0",
    "pytest>=8.0",
    "pytest-cov>=5.0",
]

[tool.ruff]
target-version = "py39"
line-length = 120

[tool.ruff.lint]
select = [
    "E",      # pycodestyle errors
    "F",      # pyflakes
    "I",      # isort
    "UP",     # pyupgrade
    "B",      # flake8-bugbear
    "C4",     # flake8-comprehensions
    "SIM",    # flake8-simplify
    "TCH",    # flake8-type-checking
]
ignore = ["T201"]

[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.ruff.format]
quote-style = "double"
indent-style = "space"

[tool.pyright]
include = ["src"]
exclude = ["tests", "**/__pycache__"]
typeCheckingMode = "standard"

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = ["-v", "--tb=short", "--strict-markers"]
"""

GITIGNORE_TEMPLATE = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
*.egg-info/
dist/
build/
.venv/
venv/
env/
.env
*.egg
uv.lock

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
Desktop.ini

# Testing
.pytest_cache/
.coverage
htmlcov/
.tox/

# Logs
logs/
*.log
"""


def check_tool_installed(name: str) -> bool:
    """检查工具是否已安装"""
    info = TOOLCHAIN_TOOLS.get(name)
    if not info:
        return False
    try:
        result = subprocess.run(info["check_cmd"], shell=True, capture_output=True, text=True, timeout=30)
        return result.returncode == 0
    except Exception:
        return False


def check_all_tools() -> dict:
    """检查所有工具状态"""
    return {name: check_tool_installed(name) for name in TOOLCHAIN_TOOLS}


def install_tool(name: str) -> bool:
    """安装指定工具"""
    info = TOOLCHAIN_TOOLS.get(name)
    if not info:
        return False
    print(f"  安装 {name}...")
    try:
        result = subprocess.run(info["install_cmd"], shell=True, capture_output=True, text=True, timeout=120)
        if result.returncode != 0:
            print(f"  ⚠️ {name} 安装可能失败：{result.stderr[:200]}")
            return False
        return True
    except Exception as e:
        print(f"  ❌ {name} 安装异常：{e}")
        return False


def detect_existing_deps(project_root: str) -> list:
    """从现有 requirements.txt 或 setup.py 检测依赖"""
    deps = []

    # 尝试 requirements.txt
    req_path = os.path.join(project_root, "requirements.txt")
    if os.path.exists(req_path):
        try:
            with open(req_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and not line.startswith('-'):
                        deps.append(line.split('==')[0].split('>=')[0].strip())
            print(f"  从 requirements.txt 检测到 {len(deps)} 个依赖")
        except Exception:
            pass

    return deps


def generate_pyproject(project_root: str, project_name: str = None, description: str = "") -> str:
    """生成 pyproject.toml"""
    if project_name is None:
        project_name = os.path.basename(os.path.abspath(project_root))

    existing_deps = detect_existing_deps(project_root)
    deps_str = "\n".join(f'    "{dep}",' for dep in existing_deps) if existing_deps else ""

    content = PYPROJECT_TEMPLATE.format(
        project_name=project_name.replace(" ", "-").lower(),
        description=description or f"{project_name} - Python project",
        existing_deps=deps_str,
    )

    pyproject_path = os.path.join(project_root, "pyproject.toml")
    with open(pyproject_path, 'w', encoding='utf-8') as f:
        f.write(content)

    return pyproject_path


def generate_gitignore(project_root: str) -> str:
    """生成 .gitignore"""
    gitignore_path = os.path.join(project_root, ".gitignore")

    if os.path.exists(gitignore_path):
        # 追加 Python 相关忽略项
        with open(gitignore_path, 'r') as f:
            existing = f.read()
        needed = [line for line in GITIGNORE_TEMPLATE.split('\n')
                  if line and not line.startswith('#') and line not in existing]
        if needed:
            with open(gitignore_path, 'a') as f:
                f.write("\n# Added by Python Code Surgeon\n")
                f.write('\n'.join(needed) + '\n')
    else:
        with open(gitignore_path, 'w') as f:
            f.write(GITIGNORE_TEMPLATE)

    return gitignore_path


def create_test_structure(project_root: str) -> str:
    """创建 tests/ 目录结构"""
    tests_dir = os.path.join(project_root, "tests")
    os.makedirs(os.path.join(tests_dir, "unit"), exist_ok=True)
    os.makedirs(os.path.join(tests_dir, "integration"), exist_ok=True)

    # conftest.py
    conftest_path = os.path.join(tests_dir, "conftest.py")
    if not os.path.exists(conftest_path):
        with open(conftest_path, 'w') as f:
            f.write('"""Pytest 全局配置和 fixtures。"""\n\nimport pytest\n\n\n')

    # __init__.py
    for subdir in ("unit", "integration"):
        init_path = os.path.join(tests_dir, subdir, "__init__.py")
        if not os.path.exists(init_path):
            with open(init_path, 'w') as f:
                f.write("")

    return tests_dir


def run_toolchain_setup(project_root: str, project_name: str = None, dry_run: bool = False):
    """执行工具链现代化全流程"""
    root = os.path.abspath(project_root)
    print(f"\n🔧 Python Code Surgeon — Phase 2: TOOLCHAIN")
    print(f"   项目：{root}")
    print()

    if dry_run:
        print("   [DRY RUN] 仅检测，不做任何修改\n")

    # Step 1: 检查工具
    print("Step 1: 检查工具链...")
    status = check_all_tools()
    for name, installed in status.items():
        icon = "✅" if installed else "❌"
        print(f"  {icon} {name}")

    if not dry_run:
        for name, installed in status.items():
            if not installed:
                if install_tool(name):
                    print(f"  ✅ {name} 安装成功")

    # Step 2: 生成 pyproject.toml
    pyproject_path = os.path.join(root, "pyproject.toml")
    if os.path.exists(pyproject_path):
        print(f"\nStep 2: pyproject.toml 已存在，跳过生成")
    else:
        print(f"\nStep 2: 生成 pyproject.toml...")
        if not dry_run:
            path = generate_pyproject(root, project_name)
            print(f"  ✅ 已生成：{path}")

    # Step 3: 生成 .gitignore
    print(f"\nStep 3: 检查 .gitignore...")
    if not dry_run:
        path = generate_gitignore(root)
        print(f"  ✅ 已更新：{path}")

    # Step 4: 创建 tests/ 目录
    tests_dir = os.path.join(root, "tests")
    if os.path.exists(tests_dir):
        print(f"\nStep 4: tests/ 目录已存在，跳过创建")
    else:
        print(f"\nStep 4: 创建 tests/ 目录...")
        if not dry_run:
            path = create_test_structure(root)
            print(f"  ✅ 已创建：{path}")

    # Step 5: 安装 dev 依赖
    print(f"\nStep 5: 安装 dev 依赖...")
    if not dry_run and os.path.exists(pyproject_path):
        try:
            subprocess.run(["uv", "sync", "--dev"], cwd=root, check=False, timeout=120)
            subprocess.run(["uv", "add", "--dev", "ruff", "ty", "pytest", "pytest-cov"], cwd=root, check=False, timeout=120)
            print(f"  ✅ dev 依赖安装完成")
        except Exception as e:
            print(f"  ⚠️ 安装失败（可稍后手动执行）：{e}")

    # Step 6: 首次 ruff fix
    print(f"\nStep 6: 首次 ruff 自动修复...")
    if not dry_run:
        try:
            subprocess.run(["uv", "run", "ruff", "check", "--fix", "."], cwd=root, check=False, timeout=120)
            subprocess.run(["uv", "run", "ruff", "format", "."], cwd=root, check=False, timeout=60)
            print(f"  ✅ ruff 自动修复完成")
        except Exception as e:
            print(f"  ⚠️ ruff 运行失败（可稍后手动执行）：{e}")

    print(f"\n{'=' * 50}")
    print(f"✅ Phase 2 TOOLCHAIN 完成！")
    if not dry_run:
        print(f"   下次运行：uv run ruff check . && uv run pytest")
    print(f"{'=' * 50}")


def main():
    parser = argparse.ArgumentParser(description="Python Code Surgeon: 工具链现代化引擎")
    parser.add_argument("path", nargs="?", default=".", help="项目根目录")
    parser.add_argument("--name", help="项目名称")
    parser.add_argument("--dry-run", action="store_true", help="仅检测，不做修改")
    args = parser.parse_args()
    run_toolchain_setup(args.path, project_name=args.name, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
