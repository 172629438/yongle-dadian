#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent_reconcile.py · 你的资产 × 永乐大典 的对账表（00-融合升级 第 2 步）

**本文件为原创 · 2026-12-15。不来自任何来源仓。**

读 --skills-dir 下的技能目录，跟 10-skills/技能库 的 994 个比，分四类：

  NEW    库里有、你没有          → 直接装（agent_install.py 正好只补这些）
  SAME   同名、SKILL.md 一样      → 跳过
  DIFF   同名、SKILL.md 不同      → 别覆盖：读两遍 + 融（40-methods/技能融合法.md）
  LOCAL  你有、库里没有          → 保留（你的独有资产）

用法：
  python tools/agent_reconcile.py --skills-dir <你的技能目录>
  python tools/agent_reconcile.py --skills-dir <你的技能目录> --out FUSION-REPORT.md
"""
import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIB = os.path.join(ROOT, "10-skills", "技能库")


def load_entries():
    with open(os.path.join(LIB, "_manifest.json"), encoding="utf-8") as f:
        return json.load(f)["entries"]


def sha16(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser(description="对账：你的技能目录 × 永乐大典 994 技能 → NEW/SAME/DIFF/LOCAL")
    ap.add_argument("--skills-dir", required=True, help="你宿主的技能目录")
    ap.add_argument("--out", default="", help="把完整对账表写成 markdown 到这个路径（可选）")
    a = ap.parse_args()

    tgt = os.path.abspath(os.path.expanduser(a.skills_dir))
    if not os.path.isdir(tgt):
        print(f"目标目录不存在：{tgt}")
        return 2

    entries = load_entries()
    names = set(e["name"] for e in entries)
    new, same, diff, broken = [], [], [], []
    for e in entries:
        n = e["name"]
        d = os.path.join(tgt, n)
        p = os.path.join(d, "SKILL.md")
        if not os.path.isdir(d):
            new.append(n)
        elif not os.path.isfile(p):
            broken.append(n)
        else:
            # 库里部分条目 skill_md_sha256 为空（471/994）——空时直接比库内文件
            want = e.get("skill_md_sha256") or sha16(os.path.join(LIB, n, "SKILL.md"))
            if sha16(p) == want:
                same.append(n)
            else:
                diff.append(n)

    local = sorted(
        d for d in os.listdir(tgt)
        if os.path.isdir(os.path.join(tgt, d)) and d not in names and not d.startswith("_")
    )

    print(f"对账：{tgt}")
    print(f"  NEW   库里有、你没有      {len(new)}   → 直接装：python tools/agent_install.py --skills-dir <同上>")
    print(f"  SAME  同名、内容一样      {len(same)}   → 跳过")
    print(f"  DIFF  同名、内容不同      {len(diff)}   → 别覆盖：读两遍 + 融（40-methods/技能融合法.md）")
    print(f"  LOCAL 你有、库里没有      {len(local)}   → 保留")
    if broken:
        print(f"  （另有 {len(broken)} 个同名目录缺 SKILL.md → 看 --out 报告）")
    for title, lst in (("NEW", new), ("DIFF", diff)):
        if lst:
            print(f"  {title} 前 20：{', '.join(lst[:20])}")

    if a.out:
        lines = ["# 融合对账表（agent_reconcile.py 生成）", "",
                 f"- 技能目录：`{tgt}`",
                 f"- 对照：`10-skills/技能库/` 994 个技能",
                 f"- NEW {len(new)} · SAME {len(same)} · DIFF {len(diff)} · LOCAL {len(local)}", ""]
        lines += ["## NEW（库里有、你没有）→ 直接装", ""] + [f"- {x}" for x in new] + [""]
        lines += ["## DIFF（同名、内容不同）→ 别覆盖，读两遍再融", ""] + [f"- {x}" for x in diff] + [""]
        lines += ["## LOCAL（你有、库里没有）→ 保留", ""] + [f"- {x}" for x in local] + [""]
        lines += ["## SAME（同名同内容）→ 跳过", ""] + [f"- {x}" for x in same] + [""]
        if broken:
            lines += ["## 同名目录但缺 SKILL.md", ""] + [f"- {x}" for x in broken] + [""]
        od = os.path.dirname(os.path.abspath(a.out))
        if od:
            os.makedirs(od, exist_ok=True)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        print(f"已写对账表：{a.out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
