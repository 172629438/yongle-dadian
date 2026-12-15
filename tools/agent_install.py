#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent_install.py · 把 994 个技能装进你宿主的技能目录（00-一键学习 第 3 步）

**本文件为原创 · 2026-12-15。不来自任何来源仓。**

把 10-skills/技能库/ 下的 994 个技能目录整个拷到 --skills-dir。
（含 references/ 与 DEPENDENCIES.md；`_variants` 与 `_*.json` 机器清单不拷。）

用法（在库根）：
  python tools/agent_install.py --skills-dir <你的技能目录>            # 装
  python tools/agent_install.py --skills-dir <你的技能目录> --dry-run   # 先看会装什么
  python tools/agent_install.py --skills-dir <你的技能目录> --verify    # 只验有没有装齐
  python tools/agent_install.py --skills-dir <你的技能目录> --force     # 同名覆盖
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIB = os.path.join(ROOT, "10-skills", "技能库")
SKIP_DIRS = {"_variants"}


def skill_names():
    return [d for d in sorted(os.listdir(LIB))
            if os.path.isdir(os.path.join(LIB, d)) and d not in SKIP_DIRS]


def missing_in(tgt, names):
    return [n for n in names if not os.path.isfile(os.path.join(tgt, n, "SKILL.md"))]


def main():
    ap = argparse.ArgumentParser(description="把永乐大典的 994 个技能装进你宿主的技能目录")
    ap.add_argument("--skills-dir", required=True, help="你宿主的技能目录（宿主设置里能查到）")
    ap.add_argument("--dry-run", action="store_true", help="只报会装什么，不写盘")
    ap.add_argument("--verify", action="store_true", help="只验：目标里 994 个技能的 SKILL.md 在不在")
    ap.add_argument("--force", action="store_true", help="目标已有同名技能时覆盖")
    a = ap.parse_args()

    names = skill_names()
    tgt = os.path.abspath(os.path.expanduser(a.skills_dir))

    if a.verify:
        miss = missing_in(tgt, names)
        ok = len(names) - len(miss)
        print(f"技能清单 {len(names)} 个 · 目标已就位 {ok} 个 · 缺 {len(miss)} 个")
        if miss:
            for n in miss[:30]:
                print("   MISSING " + n)
            print("VERIFY: FAIL —— 先跑 agent_install.py 把缺的装上")
            return 1
        print("VERIFY: OK —— 994/994 个技能都在（SKILL.md 都在）")
        return 0

    if not os.path.isdir(tgt):
        print(f"目标目录不存在：{tgt}")
        print("先确认你的技能目录（宿主设置里能查到）；要新建就自己 mkdir 之后再跑。")
        return 2

    todo, skipped = [], 0
    for n in names:
        dst = os.path.join(tgt, n)
        if os.path.exists(dst) and not a.force:
            skipped += 1
        else:
            todo.append(n)

    if a.dry_run:
        print(f"[dry-run] 会装 {len(todo)} 个 · 跳过已存在 {skipped} 个 · 目标 {tgt}")
        if todo[:5]:
            print("  例：" + "、".join(todo[:5]))
        return 0

    for i, n in enumerate(todo, 1):
        dst = os.path.join(tgt, n)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(os.path.join(LIB, n), dst)
        if len(todo) > 200 and i % 200 == 0:
            print(f"  ... {i}/{len(todo)}", file=sys.stderr)

    miss = missing_in(tgt, names)
    print(f"已装 {len(todo)} 个 · 跳过 {skipped} 个 · 目标现有 {len(names) - len(miss)}/{len(names)} 个技能")
    if miss:
        for n in miss[:30]:
            print("   MISSING " + n)
        print("INSTALL: 没装齐 —— 看上面的 MISSING；目录不可写？")
        return 1
    print("INSTALL: OK —— 994/994 个技能就位")
    print("下一步：python tools/agent_route_check.py --skills-dir <同一个路径>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
