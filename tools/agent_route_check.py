#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent_route_check.py · 路由自检（00-一键学习 第 4 步）

**本文件为原创 · 2026-12-15。不来自任何来源仓。**

核四件事（全过 → ROUTE: OK）：
  1. 994 个技能在 --skills-dir 里、都有 SKILL.md
  2. 路由引擎 skill-orchestrator 在位（SKILL.md + references）
  3. 路由引擎点名的技能，全部在目标里
  4. 994 个 SKILL.md 的 frontmatter 有 name + description

用法：
  python tools/agent_route_check.py --skills-dir <你的技能目录>
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIB = os.path.join(ROOT, "10-skills", "技能库")


def manifest_names():
    with open(os.path.join(LIB, "_manifest.json"), encoding="utf-8") as f:
        return [e["name"] for e in json.load(f)["entries"]]


def orchestrator_text(tgt):
    """读目标里装好的 skill-orchestrator 的 SKILL.md + references/*.md。"""
    od = os.path.join(tgt, "skill-orchestrator")
    if not os.path.isdir(od):
        return None, 0
    parts, n = [], 0
    for dp, _dn, fn in os.walk(od):
        for f in fn:
            if f.endswith(".md"):
                with open(os.path.join(dp, f), encoding="utf-8", errors="replace") as fh:
                    parts.append(fh.read())
                n += 1
    return "\n".join(parts), n


def main():
    ap = argparse.ArgumentParser(description="路由自检：路由引擎点名的技能在不在你的技能目录里")
    ap.add_argument("--skills-dir", required=True, help="你宿主的技能目录（agent_install.py 装到的那个）")
    a = ap.parse_args()

    tgt = os.path.abspath(os.path.expanduser(a.skills_dir))
    names = manifest_names()
    ok = True

    miss = [n for n in names if not os.path.isfile(os.path.join(tgt, n, "SKILL.md"))]
    print(f"[1] 技能到位：{len(names) - len(miss)}/{len(names)}")
    if miss:
        ok = False
        print("    MISSING: " + ", ".join(miss[:20]))

    text, nref = orchestrator_text(tgt)
    if text is None:
        print("[2] 路由引擎 skill-orchestrator：不在位")
        ok = False
        text = ""
    else:
        print(f"[2] 路由引擎 skill-orchestrator：在位（{nref} 份 md：SKILL.md + references）")

    mentioned = sorted(
        n for n in names
        if text and re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", text)
    )
    miss_set = set(miss)
    miss_route = [n for n in mentioned if n in miss_set]
    print(f"[3] 路由引擎点名 {len(mentioned)} 个技能 · 目标里缺 {len(miss_route)} 个")
    if miss_route:
        ok = False
        print("    MISSING: " + ", ".join(miss_route[:20]))

    bad_fm = []
    for n in names:
        p = os.path.join(tgt, n, "SKILL.md")
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8", errors="replace") as fh:
            head = fh.read(3000)
        if not (re.search(r"^name:\s*\S", head, re.M) and re.search(r"^description:", head, re.M)):
            bad_fm.append(n)
    print(f"[4] frontmatter（name + description）：{len(names) - len(bad_fm)}/{len(names)} 过")
    if bad_fm:
        ok = False
        print("    BAD: " + ", ".join(bad_fm[:20]))

    if ok:
        print(f"ROUTE: OK —— 路由引擎在位 + 点名的 {len(mentioned)} 个技能都在 + {len(names)} 技能都有 frontmatter")
        return 0
    print("ROUTE: FAIL —— 看上面的缺口（多半是没装完，或 --skills-dir 指错了）")
    return 1


if __name__ == "__main__":
    sys.exit(main())
