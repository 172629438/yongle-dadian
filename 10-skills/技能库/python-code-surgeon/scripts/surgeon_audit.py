#!/usr/bin/env python3
"""Phase 1: 全维度审计引擎。扫描 Python 项目，输出诊断报告。"""

import os
import re
import sys
import ast
import json
import argparse
from pathlib import Path
from collections import defaultdict
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple


@dataclass
class Issue:
    severity: str  # P0, P1, P2, P3
    category: str  # bare_except, god_file, no_tests, etc.
    file: str
    line: int
    message: str
    fix_hint: str = ""


@dataclass
class AuditReport:
    project_root: str
    total_files: int = 0
    total_lines: int = 0
    total_classes: int = 0
    total_functions: int = 0
    has_tests: bool = False
    test_coverage_pct: float = 0.0
    has_pyproject: bool = False
    has_ruff_config: bool = False
    has_type_checker: bool = False
    arch_style: str = "unknown"
    issues: List[Issue] = field(default_factory=list)
    health_score: int = 100

    def add_issue(self, severity: str, category: str, file: str, line: int, message: str, fix_hint: str = ""):
        self.issues.append(Issue(severity, category, file, line, message, fix_hint))
        penalties = {"P0": 15, "P1": 8, "P2": 3, "P3": 1}
        self.health_score = max(0, self.health_score - penalties.get(severity, 1))


def find_python_files(root: str) -> List[str]:
    """递归查找所有 .py 文件，排除 __pycache__ 和 .git"""
    py_files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ('__pycache__', '.git', '.venv', 'venv', 'node_modules')]
        for f in filenames:
            if f.endswith('.py'):
                py_files.append(os.path.join(dirpath, f))
    return py_files


def scan_bare_excepts(filepath: str, report: AuditReport):
    """扫描裸 except: 和裸 except Exception:"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
    except Exception:
        return

    rel = os.path.relpath(filepath, report.project_root)
    bare_count = 0
    broad_count = 0

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if re.match(r'^\s*except\s*:', stripped):
            bare_count += 1
            report.add_issue("P0", "bare_except", rel, i,
                             f"裸 except: 会吞掉 KeyboardInterrupt 和 SystemExit",
                             "使用具体的异常类型，如 except (ValueError, OSError):")
        elif re.match(r'^\s*except\s+Exception\s*:', stripped):
            broad_count += 1
            # 只在数量过多时报告
            if broad_count > 5:  # 每个文件超过5个才报
                report.add_issue("P1", "broad_except", rel, i,
                                 f"过于宽泛的 except Exception（本文件第 {broad_count} 处）",
                                 "考虑使用更具体的异常类型")


def scan_god_files(filepath: str, report: AuditReport):
    """扫描超大文件"""
    try:
        lines = sum(1 for _ in open(filepath, 'r', encoding='utf-8', errors='replace'))
    except Exception:
        return

    rel = os.path.relpath(filepath, report.project_root)
    report.total_lines += lines

    if lines > 5000:
        report.add_issue("P0", "god_file", rel, 1,
                         f"文件过大（{lines} 行），需要拆分",
                         "按关注点拆包：core / gui / io / config")
    elif lines > 2000:
        report.add_issue("P1", "large_file", rel, 1,
                         f"文件偏大（{lines} 行），建议考虑拆分",
                         "提取独立子模块")
    elif lines > 1000:
        report.add_issue("P2", "medium_file", rel, 1,
                         f"文件较大（{lines} 行），可择机拆分",
                         "")


def scan_magic_numbers(filepath: str, report: AuditReport):
    """扫描代码中的魔法数字"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except Exception:
        return

    rel = os.path.relpath(filepath, report.project_root)
    # 匹配赋值/比较中的裸数字（排除 0, 1, -1, 100 和已有注释的行）
    patterns = re.finditer(r'(?<![a-zA-Z_\"\'\d\.])(\d{2,6})(?![a-zA-Z_\"\'\d\.])', content)
    magic_count = 0
    allowed = {0, 1, 2, 10, 24, 60, 100, 365, 1024, 1440}

    for m in patterns:
        num = int(m.group(1))
        if num not in allowed:
            magic_count += 1
            if magic_count <= 3:  # 最多报3个
                lineno = content[:m.start()].count('\n') + 1
                report.add_issue("P2", "magic_number", rel, lineno,
                                 f"魔法数字 {num}，应定义为命名常量",
                                 f"在模块顶部定义：_{m.group(1).upper()}_CONSTANT = {num}")


def scan_global_state(filepath: str, report: AuditReport):
    """扫描全局可变状态"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
    except Exception:
        return

    rel = os.path.relpath(filepath, report.project_root)

    for i, line in enumerate(lines, 1):
        if re.match(r'^\s*global\s+', line):
            report.add_issue("P1", "global_state", rel, i,
                             "存在 global 语句，表明模块级可变状态",
                             "封装到类属性或使用依赖注入")
        if re.match(r'^[A-Z_]{2,}\s*=\s*\[', line) or re.match(r'^[A-Z_]{2,}\s*=\s*\{', line):
            report.add_issue("P1", "mutable_global", rel, i,
                             "模块级可变容器（list/dict），多线程不安全",
                             "使用 dataclass + 实例属性，或在 __init__ 中初始化")


def scan_import_star(filepath: str, report: AuditReport):
    """扫描 import *"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            for i, line in enumerate(f, 1):
                if 'import *' in line:
                    rel = os.path.relpath(filepath, report.project_root)
                    report.add_issue("P2", "import_star", rel, i,
                                     "from X import * 会污染命名空间",
                                     "显式导入需要的名称")
    except Exception:
        pass


def detect_project_type(root: str) -> dict:
    """检测项目类型和工具链状态"""
    info = {
        "has_pyproject": os.path.exists(os.path.join(root, "pyproject.toml")),
        "has_setup_py": os.path.exists(os.path.join(root, "setup.py")),
        "has_requirements": os.path.exists(os.path.join(root, "requirements.txt")),
        "has_tests": False,
        "has_ruff": False,
        "has_type_checker": False,
        "has_ci": False,
    }

    # 检查 pyproject.toml 中的工具配置
    pyproject = os.path.join(root, "pyproject.toml")
    if info["has_pyproject"]:
        try:
            with open(pyproject, 'r') as f:
                content = f.read()
            info["has_ruff"] = "[tool.ruff]" in content
            info["has_type_checker"] = "[tool.pyright]" in content or "[tool.mypy]" in content
        except Exception:
            pass

    # 检查测试目录
    for test_dir in ("tests", "test", "testing"):
        if os.path.isdir(os.path.join(root, test_dir)):
            info["has_tests"] = True
            break

    # 检查 CI
    for ci_file in (".github/workflows", ".gitlab-ci.yml", "Jenkinsfile"):
        if os.path.exists(os.path.join(root, ci_file)):
            info["has_ci"] = True
            break

    return info


def classify_arch_style(files: List[str], report: AuditReport) -> str:
    """分类架构风格"""
    if len(files) == 1:
        size_kb = os.path.getsize(files[0]) / 1024
        if size_kb > 200:
            return "单文件巨石 (Monolithic Script)"
        return "单文件脚本"
    elif len(files) <= 5:
        return "小型模块化"
    elif any('gui' in f.lower() or 'ui' in f.lower() for f in files):
        return "桌面应用 (Desktop App)"
    elif any('api' in f.lower() or 'views' in f.lower() or 'routes' in f.lower() for f in files):
        return "Web 服务 (Web Service)"
    else:
        return "中型模块化"


def run_audit(project_root: str, quick: bool = False) -> AuditReport:
    """执行全维度审计"""
    root = os.path.abspath(project_root)
    report = AuditReport(project_root=root)

    # 项目信息
    py_files = find_python_files(root)
    report.total_files = len(py_files)
    report.arch_style = classify_arch_style(py_files, report)

    # 工具链检测
    info = detect_project_type(root)
    report.has_pyproject = info["has_pyproject"]
    report.has_ruff_config = info["has_ruff"]
    report.has_type_checker = info["has_type_checker"]
    report.has_tests = info["has_tests"]

    if not info["has_pyproject"]:
        report.add_issue("P1", "no_pyproject", ".", 1,
                         "缺少 pyproject.toml，应使用 uv + ruff + ty 工具链",
                         "uv init && 参考 PCS Phase 2 配置")

    if not info["has_ruff"]:
        report.add_issue("P2", "no_linter", ".", 1,
                         "缺少 ruff 配置，无自动化静态分析",
                         "在 pyproject.toml 中添加 [tool.ruff] 配置")

    if not info["has_type_checker"]:
        report.add_issue("P2", "no_type_checker", ".", 1,
                         "缺少类型检查器配置（ty / pyright / mypy）",
                         "在 pyproject.toml 中添加 [tool.pyright] 配置")

    if not info["has_tests"]:
        report.add_issue("P0", "no_tests", ".", 1,
                         "项目无任何测试！重构和优化没有安全网",
                         "创建 tests/ 目录，用 pytest + Fake 模式建立测试")
    report.total_files = len(py_files)

    # 逐文件扫描
    for fp in py_files:
        scan_bare_excepts(fp, report)
        scan_god_files(fp, report)
        if not quick:
            scan_global_state(fp, report)
            scan_import_star(fp, report)
            scan_magic_numbers(fp, report)

    return report


def print_report(report: AuditReport, format: str = "text"):
    """输出诊断报告"""
    if format == "json":
        print(json.dumps({
            "health_score": report.health_score,
            "arch_style": report.arch_style,
            "total_files": report.total_files,
            "total_lines": report.total_lines,
            "has_tests": report.has_tests,
            "has_pyproject": report.has_pyproject,
            "has_ruff_config": report.has_ruff_config,
            "has_type_checker": report.has_type_checker,
            "issues": [{"severity": i.severity, "category": i.category,
                        "file": i.file, "line": i.line, "message": i.message}
                       for i in report.issues]
        }, indent=2, ensure_ascii=False))
        return

    print("=" * 60)
    print(f"📊 诊断报告：{os.path.basename(report.project_root)}")
    print("=" * 60)
    print(f"\n整体健康度：{report.health_score}/100")
    print(f"架构风格：{report.arch_style}")
    print(f"文件数：{report.total_files} 个 .py 文件")
    print(f"总行数：{report.total_lines:,} 行")
    print(f"测试：{'✅ 有' if report.has_tests else '❌ 无'}")
    print(f"pyproject.toml：{'✅' if report.has_pyproject else '❌'}")
    print(f"Ruff 配置：{'✅' if report.has_ruff_config else '❌'}")
    print(f"类型检查器：{'✅' if report.has_type_checker else '❌'}")

    # 按严重程度分组
    by_severity = defaultdict(list)
    for issue in report.issues:
        by_severity[issue.severity].append(issue)

    for sev in ("P0", "P1", "P2", "P3"):
        issues = by_severity.get(sev, [])
        if not issues:
            continue
        labels = {"P0": "🔴 阻塞级", "P1": "🟡 高危", "P2": "🟢 中危", "P3": "⚪ 低危"}
        print(f"\n## {labels[sev]}（{len(issues)} 项）")
        for issue in issues:
            print(f"  [{issue.category}] {issue.file}:{issue.line}")
            print(f"    {issue.message}")
            if issue.fix_hint:
                print(f"    💡 {issue.fix_hint}")

    print(f"\n{'=' * 60}")
    if report.health_score >= 80:
        print("✅ 项目整体健康，可进入优化阶段")
    elif report.health_score >= 50:
        print("⚠️ 建议先修复 P0/P1 问题再优化")
    else:
        print("🔴 项目需要系统性治理，建议从 Phase 1 → Phase 2 开始")


def main():
    parser = argparse.ArgumentParser(description="Python Code Surgeon: 全维度审计引擎")
    parser.add_argument("path", nargs="?", default=".", help="项目根目录")
    parser.add_argument("--quick", action="store_true", help="快速模式（跳过魔法数字/全局状态扫描）")
    parser.add_argument("--json", action="store_true", help="JSON 输出")
    args = parser.parse_args()

    report = run_audit(args.path, quick=args.quick)
    fmt = "json" if args.json else "text"
    print_report(report, format=fmt)
    sys.exit(0 if report.health_score >= 80 else 1)


if __name__ == "__main__":
    main()
