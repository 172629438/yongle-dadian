#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""selfcheck.py — 仓库自证：结构完整 / 索引数字可复算 / 无空壳

**本库原创。** 不来自任何来源仓。

配套 90-meta/AUTONOMY.md 第三节的自证义务。与另外三件套分工：
  sanitize_check  管「有没有敏感信息」
  link_check      管「引用指向的东西是否存在」
  deadref_check   管「有没有引用已删文件」
  selfcheck（本件）管「这个库还是不是它自己」——结构、数字、空壳。

用法：
  python tools/selfcheck.py           # 体检，输出 PASS/WARN/FAIL
  python tools/selfcheck.py --fix-index   # 顺手把 INDEX 的数字改成实测值

退出码 0 = 全绿（或只有 WARN），1 = 有 FAIL。
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED_FILES = [
    "README.md", "INDEX.md", "QUICKSTART.md", "CONTRIBUTING.md", "LICENSE.md",
    os.path.join("90-meta", "AUTONOMY.md"),
    os.path.join("90-meta", "editorial-principles.md"),
    os.path.join("90-meta", "sanitization.md"),
    os.path.join("90-meta", "intake-log.md"),
]
REQUIRED_DIRS = ["01-core", "10-skills", "20-experience", "30-tools",
                 "40-methods", "50-cases", "60-patterns", "70-external",
                 "90-meta", "tools", "_inbox"]

fails, warns = [], []


def F(msg):
    fails.append(msg)


def W(msg):
    warns.append(msg)


def walk_md():
    out = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in files:
            if f.endswith(".md"):
                out.append(os.path.join(base, f))
    return out


def rel(p):
    return os.path.relpath(p, ROOT).replace("\\", "/")


def count_files():
    n = 0
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != ".git"]
        n += len(files)
    return n


def check_structure():
    print("\n=== 结构完整性 ===")
    for f in REQUIRED_FILES:
        p = os.path.join(ROOT, f)
        if not os.path.isfile(p):
            F("缺必需文件: " + f)
        elif os.path.getsize(p) == 0:
            F("必需文件是空的: " + f)
    for d in REQUIRED_DIRS:
        if not os.path.isdir(os.path.join(ROOT, d)):
            F("缺顶层目录: " + d)
    print("  必需文件 %d / 顶层目录 %d 已核" % (len(REQUIRED_FILES), len(REQUIRED_DIRS)))


def check_empty():
    print("\n=== 空壳文件 ===")
    empties = [rel(p) for p in walk_md() if os.path.getsize(p) == 0]
    if empties:
        for e in empties:
            F("0 字节 md: " + e)
    else:
        print("  无 0 字节 md")


def check_readme_per_dir():
    print("\n=== 目录 README ===")
    missing = []
    for d in REQUIRED_DIRS:
        p = os.path.join(ROOT, d, "README.md")
        if not os.path.isfile(p):
            missing.append(d)
    if missing:
        for m in missing:
            W("目录缺 README.md: " + m)
    else:
        print("  各目录均有 README")


def check_index_numbers():
    print("\n=== INDEX 数字可复算 ===")
    p = os.path.join(ROOT, "INDEX.md")
    if not os.path.isfile(p):
        F("INDEX.md 不存在，无法核数字")
        return
    txt = open(p, encoding="utf-8").read()
    m = re.search(r"(\d+)\s*个文件（\s*(\d+)\s*份\s*md）", txt)
    if not m:
        W("INDEX.md 里没找到『N 个文件（M 份 md）』的声明，跳过数字核对")
        return
    declared_files, declared_md = int(m.group(1)), int(m.group(2))
    real_files, real_md = count_files(), len(walk_md())
    print("  声明: %d 文件 / %d md" % (declared_files, declared_md))
    print("  实测: %d 文件 / %d md" % (real_files, real_md))
    if declared_files != real_files:
        F("文件数不符：声明 %d，实测 %d（差 %+d）" % (declared_files, real_files, real_files - declared_files))
    if declared_md != real_md:
        F("md 数不符：声明 %d，实测 %d（差 %+d）" % (declared_md, real_md, real_md - declared_md))


def check_intake_log():
    print("\n=== 收录台账 ===")
    p = os.path.join(ROOT, "90-meta", "intake-log.md")
    if not os.path.isfile(p):
        F("intake-log.md 缺失")
        return
    txt = open(p, encoding="utf-8").read()
    rows = [l for l in txt.splitlines() if l.strip().startswith("|") and "---" not in l]
    print("  台账表格行（含表头）: %d" % len(rows))
    if len(rows) < 2:
        W("intake-log 里没有有效记录行")


def check_autonomy():
    print("\n=== 自治章程 ===")
    p = os.path.join(ROOT, "90-meta", "AUTONOMY.md")
    if not os.path.isfile(p):
        F("AUTONOMY.md 缺失——自治没有章程，等于没有边界")
        return
    txt = open(p, encoding="utf-8").read()
    need = ["绿区", "黄区", "红区", "自证", "回滚"]
    miss = [k for k in need if k not in txt]
    if miss:
        F("AUTONOMY.md 缺关键段: " + " / ".join(miss))
    else:
        print("  三色分区 / 自证 / 回滚 齐备")


def fix_index():
    p = os.path.join(ROOT, "INDEX.md")
    if not os.path.isfile(p):
        return
    txt = open(p, encoding="utf-8").read()
    rf, rm = count_files(), len(walk_md())
    new = re.sub(r"(\d+)(\s*个文件（\s*)(\d+)(\s*份\s*md）)",
                 lambda m: "%d%s%d%s" % (rf, m.group(2), rm, m.group(4)), txt, count=1)
    if new != txt:
        open(p, "w", encoding="utf-8").write(new)
        print("\n[fixed] INDEX.md 数字已改为 %d 文件 / %d md" % (rf, rm))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix-index", action="store_true")
    args = ap.parse_args()

    print("selfcheck · %s" % ROOT)
    check_structure()
    check_empty()
    check_readme_per_dir()
    check_index_numbers()
    check_intake_log()
    check_autonomy()

    if args.fix_index:
        fix_index()

    print("\n=== 结果 ===")
    for w in warns:
        print("  WARN " + w)
    for f in fails:
        print("  FAIL " + f)
    if not fails:
        print("  PASS %d 项检查通过，%d 条提示" % (6, len(warns)))
        return 0
    print("  %d 项不通过" % len(fails))
    return 1


if __name__ == "__main__":
    sys.exit(main())
