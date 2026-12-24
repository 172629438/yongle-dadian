#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""link_check.py · 索引与正文校验

查四件事：
1. 路径引用是否真存在——**扫描范围是全部 md，不只四个索引**
2. 每个目录是否有 README
3. 每个被收录文件的头部是否有来源标注
4. 只写文件名不写路径的引用（byname）——**默认报出来，人工判路径**

退出码 0 = 全绿。

v3（2026-12-11）：原来的扫描范围只有 INDEX / README / QUICKSTART / CONTRIBUTING，
复核员指出「正文互引的断链不在检查内」。改为扫全库 120+ 份 md。
byname 也不再静默放行——只报不判，由人决定（清单在输出末尾）。
"""
import os
import re
import sys
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# v3：空列表 = 扫全库所有 md。保留这个变量是为了需要时收窄范围（调试用）。
INDEX_FILES = []
SKIP_DIRS = {".git", "__pycache__", "_inbox", "node_modules", "技能库", "_variants", ".github"}
# 2026-12-24：.github 不进目录 README / 来源 / 链扫描。GitHub 取 .github/README.md 优先于根 README，
# 在那里放 README 会把仓库首页的大 README 顶掉（已踩一次）。
# `技能库` 为什么可跳：994 个第三方/四仓技能原样收录，自带各自的互相引用（SKILL.md / package.json）。
# 本库的路径规则针对「本库自己写的文档」；拿它去查别人的技能，报的 2000+ 条全是噪声。
# **代价**：技能库内部的真死链本检查器看不见（2026-12-15 核实：并无所谓「入口体检」，原注释写错了；技能库是原样搬运，内部互链不作本库承诺）。
# 判定记录类文件：它们本来就该引用已删/已改的路径
LINK_EXEMPT = {"deleted-files.txt", "逐份复核表.md", "intake-log.md", "sanitization-report.md",
               "删节补录.md"}

# 行内代码里的路径：`xxx.md` / `xxx/` / `xxx.py`
CODE_PATH = re.compile(r"`([A-Za-z0-9_\-./\u4e00-\u9fff]+\.(?:md|py|json|yaml|yml|txt|js|mjs))`")
DIR_PATH = re.compile(r"`([A-Za-z0-9_\-/\u4e00-\u9fff]+/)`")
# v2 补：含斜杠但无扩展名的裸路径（如 `40-methods/methodology`）。
# 盲区来源：2026-12-11 的只读复核指出，INDEX 里一处真断链因为不带 .md 而永远抓不到。
SLASH_PATH = re.compile(r"`([A-Za-z0-9_\-./\u4e00-\u9fff]*/[A-Za-z0-9_\-./\u4e00-\u9fff]+)`")


# 本库顶层目录（白名单）。只有以这些前缀开头的引用才当「库内引用」检查；
# 其余（源仓路径如 10-rules/、本机文件如 config.yaml）不是本库的东西，不算断链。
# 教训：2026-12-11 把扫描范围从四个索引扩到全库，一下报出 641 处「断链」，
# 九成是源仓路径。**扩范围必须同时配白名单，否则噪声淹没真信号。**
TOP_DIRS = ("01-core/", "10-skills/", "20-experience/", "30-tools/", "40-methods/",
            "50-cases/", "60-patterns/", "70-external/", "90-meta/", "_inbox/")
# 故意不收 "tools/"：源仓与本库都叫 tools，撞名。
# `tools/pptx_layout.py` 这类引用指的是源仓的本机工具，不是本库 5 个检查器。
# 本库自己的 tools 引用会在文件内写成完整相对路径且真实存在，不会误报。
TOP_FILES = ("README.md", "INDEX.md", "QUICKSTART.md", "CONTRIBUTING.md", "LICENSE.md")


def in_this_repo(r):
    return r.startswith(TOP_DIRS) or r in TOP_FILES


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


def iter_md():
    """全库 md 文件（跳过 SKIP_DIRS 与 LINK_EXEMPT）"""
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".md") or fn in LINK_EXEMPT:
                continue
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            # 精读报告是「当时的计划」，里面写的是拟收录文件名，不等于最终落位
            if rel.startswith("90-meta/repo-inventory/"):
                continue
            yield rel, p


def check_links():
    names = collect_names()
    missing, checked, byname_list = [], 0, []
    files = INDEX_FILES if INDEX_FILES else [r for r, _ in iter_md()]
    for idx in files:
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
            # 裸文件名（不带目录）：不在白名单内，单独按「库内是否唯一」判
            if "/" not in r:
                base = os.path.basename(r)
                n = names.get(base, 0)
                if n == 1:
                    byname_list.append({"file": idx, "ref": r})
                elif n > 1:
                    missing.append({"index": idx, "ref": r + f"（库内 {n} 份同名，歧义）"})
                # n == 0：不是本库文件。可能是源仓路径或本机文件，不当断链。
                continue
            # 带目录但不属于本库顶层目录 —— 源仓/本机路径，不当断链
            if not in_this_repo(r):
                continue
            base = os.path.basename(r)
            if "/" not in r and names.get(base, 0) == 1:
                byname_list.append({"file": idx, "ref": r})
                continue
            missing.append({"index": idx, "ref": r})
    return checked, missing, byname_list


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
    checked, missing, byname_list = check_links()
    no_readme = check_dir_readme()
    total, no_src = check_provenance()
    r = {
        "links_checked": checked, "links_missing": len(missing),
        "links_byname": len(byname_list),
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
    if byname_list and os.environ.get("LINK_VERBOSE"):
        print("--- 只写文件名不写路径（库内唯一，能定位；LINK_VERBOSE=1 才列） ---")
        for b in byname_list[:40]:
            print(f"  {b['file']} -> {b['ref']}")
        if len(byname_list) > 40:
            print(f"  … 共 {len(byname_list)} 条")
    ok = not missing and not no_readme and not no_src
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
