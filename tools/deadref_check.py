#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""deadref_check.py · 已删文件的反向引用检查

**本文件为原创。** 补 `link_check.py` 查不出的那一类：
link_check 只认带 `.md` 的完整路径，查不出「正文里提了个裸文件名，而那个文件已经删了」。

机制：`90-meta/deleted-files.txt` 记每次删除的文件名（一行一个，不含扩展名）。
本脚本扫全库 md，凡提到这些名字就报出来，逐个人工判断：
  - 是「来源出处」（提到它从哪来）→ 可留
  - 是「指路」（让你去读它）→ 必须改

用法：
  python tools/deadref_check.py
  python tools/deadref_check.py --add 文件名      # 记一次删除
"""
import argparse
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "90-meta", "deleted-files.txt")
SKIP_DIRS = {".git", "__pycache__", "node_modules", "技能库", "_variants"}
# `技能库` 同 link_check：第三方技能自己的 references 会提它们自己历史里的名字，
# 拿本库的删除台账去查它们是错位。**代价**：技能库内部的真死引用看不见。
# 判定记录类文件本来就该提到被删的东西
EXEMPT_FILES = {"deleted-files.txt", "逐份复核表.md", "intake-log.md", "sanitization-report.md",
                "删节补录.md", "收录判据-清单还是方法.md"}


def load_ledger():
    """返回 [(old, new_or_None)]。`a -> b` 表示改名，其余表示删除。"""
    if not os.path.exists(LEDGER):
        return []
    out = []
    with io.open(LEDGER, encoding="utf-8") as f:
        for l in f:
            l = l.strip()
            if not l or l.startswith("#"):
                continue
            if "->" in l:
                old, new = [x.strip() for x in l.split("->", 1)]
                out.append((old, new))
            else:
                out.append((l, None))
    return out


def add(name):
    items = load_ledger()
    if any(o == name for o, _ in items):
        print(f"已在台账里：{name}")
        return 0
    with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as f:
        f.write(name + "\n")
    print(f"已记入台账：{name}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--add")
    args = ap.parse_args()
    if args.add:
        return add(args.add)

    deleted = load_ledger()
    if not deleted:
        print("台账为空，没有可查的已删文件")
        return 0

    hits = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if not f.endswith(".md") or f in EXEMPT_FILES:
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            if rel.startswith("90-meta/repo-inventory/"):
                continue  # 精读报告里提到被删的是判定记录，正常
            try:
                t = io.open(p, encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            # 已人工判定为「来源出处」的，在文件里加 <!-- deadref-ok: 名称 --> 即可跳过
            okmarks = set(re.findall(r"deadref-ok:\s*([^>]+?)\s*-->", t))
            for old, new in deleted:
                if old in okmarks:
                    continue
                # 文件名本身含该名称（如「能力图谱-company版」中的「能力图谱」）→ 不是引用
                if old in rel:
                    continue
                # 名称后面紧跟 - 的（如「能力图谱」命中「能力图谱-company版」）算子串误报
                if not re.search(re.escape(old) + r"(?!-)", t):
                    continue
                # 改名类：只要文中也出现了新名，就算已更新到位
                if new and new in t:
                    continue
                hits.append((rel, f"{old} -> {new}" if new else old))

    print(f"台账 {len(deleted)} 个已删文件名，命中 {len(hits)} 处")
    for rel, name in hits:
        print(f"  {rel} -> {name}")

    if not hits:
        print("DEADREF: 0")
        return 0

    print("\n判定规则：")
    print("  来源出处（提到它从哪来）→ 可留，但在本文件里加一句说明")
    print("  指路（让你去读它）→ 必须改成现存文件")
    print("  子串误报（如「能力图谱」命中「能力图谱-company版」）→ 已自动忽略")
    print("  已判定可留的，在该文件里加 <!-- deadref-ok: 名称 --> 即可永久跳过")
    print("DEADREF:", len(hits))
    return 1


if __name__ == "__main__":
    sys.exit(main())
