#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""link_check.py · 索引校验

查三件事：
1. 索引类文件（INDEX / README / QUICKSTART）里引用的路径是否真存在
2. 每个目录是否有 README（或有文件被总索引收录）
3. 每个被收录文件的头部是否有来源标注

退出码 0 = 全绿。
"""
import os
import re
import sys
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_FILES = ["INDEX.md", "README.md", "QUICKSTART.md", "CONTRIBUTING.md"]
SKIP_DIRS = {".git", "__pycache__", "_inbox", "node_modules"}

# 行内代码里的路径：`xxx.md` / `xxx/` / `xxx.py`
CODE_PATH = re.compile(r"`([A-Za-z0-9_\-./\u4e00-\u9fff]+\.(?:md|py|json|yaml|yml|txt|js|mjs))`")
DIR_PATH = re.compile(r"`([A-Za-z0-9_\-/\u4e00-\u9fff]+/)`")
# v2 补：含斜杠但无扩展名的裸路径（如 `40-methods/methodology`）。
# 盲区来源：2026-12-11 的只读复核指出，INDEX 里一处真断链因为不带 .md 而永远抓不到。
SLASH_PATH = re.compile(r"`([A-Za-z0-9_\-./\u4e00-\u9fff]*/[A-Za-z0-9_\-./\u4e00-\u9fff]+)`")


def norm(p):
    return p.rstrip("/")


def collect_names():
    """库内所有文件名 → 出现次数，用于「只写文件名不写路径」的引用判定"""
    names = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            names[fn] = names.get(fn, 0) + 1
    return names


def check_links():
    names = collect_names()
    missing, checked, byname = [], 0, 0
    for idx in INDEX_FILES:
        fp = os.path.join(ROOT, idx)
        if not os.path.exists(fp):
            continue
        with open(fp, encoding="utf-8") as f:
            text = f.read()
        refs = set(CODE_PATH.findall(text)) | set(DIR_PATH.findall(text)) | set(SLASH_PATH.findall(text))
        for r in refs:
            r = norm(r)
            if not r or r.startswith("http"):
                continue
            # 排除明显是命令/占位的东西
            if any(x in r for x in ("%", "<", ">", "…", "xxx")):
                continue
            checked += 1
            if os.path.exists(os.path.join(ROOT, r.replace("/", os.sep))):
                continue
            # 退一步：只写了文件名，且该文件名在库内唯一 → 算通过（但计入 byname）
            base = os.path.basename(r)
            if "/" not in r and names.get(base, 0) == 1:
                byname += 1
                continue
            missing.append({"index": idx, "ref": r})
    return checked, missing, byname


def check_dir_readme():
    no_readme = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        rel = os.path.relpath(dirpath, ROOT).replace(os.sep, "/")
        if rel == ".":
            continue
        if not any(f.lower() == "readme.md" for f in filenames):
            no_readme.append(rel)
    return no_readme


def check_provenance():
    """每个收录文件头部必须有「来源仓」或标明是本库原创"""
    no_src, total = [], 0
    SELF_MADE = {"README.md", "INDEX.md", "QUICKSTART.md", "CONTRIBUTING.md",
                 "LICENSE.md", "sanitize_check.py", "intake.py", "link_check.py"}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith((".md", ".py")):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, "/")
            if fn in SELF_MADE or rel.startswith("90-meta/specs"):
                continue
            if fn.lower() == "readme.md" and rel.count("/") == 1:
                continue
            total += 1
            with open(os.path.join(dirpath, fn), encoding="utf-8", errors="replace") as f:
                head = f.read(1200)
            if ("来源仓" not in head and "本文件为原创" not in head
                    and "本文件为生成物" not in head
                    and "**来源**" not in head
                    and "来源：" not in head and "本技能" not in head):
                no_src.append(rel)
    return total, no_src


def main():
    checked, missing, byname = check_links()
    no_readme = check_dir_readme()
    total, no_src = check_provenance()
    r = {
        "links_checked": checked, "links_missing": len(missing),
        "links_byname_ok": byname,
        "dirs_without_readme": len(no_readme),
        "files_checked": total, "files_without_source": len(no_src),
    }
    print(json.dumps(r, ensure_ascii=False))
    if missing:
        print("--- 断链 ---")
        for m in missing[:30]:
            print(f"  {m['index']} -> {m['ref']}")
    if no_readme:
        print("--- 缺 README 的目录 ---")
        for d in no_readme:
            print(f"  {d}/")
    if no_src:
        print("--- 无来源标注 ---")
        for f in no_src[:30]:
            print(f"  {f}")
    ok = not missing and not no_readme and not no_src
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
