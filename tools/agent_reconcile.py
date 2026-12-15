#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent_reconcile.py — 你的资产 × 永乐大典 的对账表（00-融合升级 第 2 步）

**本文件为原创 · 2026-12-15。不来自任何来源仓。**

读 --skills-dir 下的技能目录，跟 10-skills/技能库 的 994 个比，分四类：
  NEW    库里有、你没有           → 直接装（agent_install.py 正好只补这些）
  SAME   同名、SKILL.md 一样      → 跳过
  DIFF   同名、SKILL.md 不同      → 别覆盖：读两遍 + 融（40-methods/技能融合法.md）
  LOCAL  你有、库里没有           → 保留（你的独有资产）

哈希口径（2026-12-16 修）：sha256 前 16 位，**行尾先归一成 LF 再算**。
同一份文件在 LF 检出 / CRLF 检出下哈希相同——不因换台机器就全变 DIFF。

用法：
  python tools/agent_reconcile.py --skills-dir <你的技能目录>
  python tools/agent_reconcile.py --skills-dir <你的技能目录> --out <仓库外>/FUSION-REPORT.md --json-out <仓库外>/FUSION-REPORT.json
  python tools/agent_reconcile.py --selftest
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIB = os.path.join(ROOT, "10-skills", "技能库")


def load_entries():
    with open(os.path.join(LIB, "_manifest.json"), encoding="utf-8") as f:
        return json.load(f)["entries"]


def sha16(path):
    """SKILL.md 的规范哈希：先 CRLF→LF 再 sha256，取前 16 位。"""
    with open(path, "rb") as fh:
        data = fh.read().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()[:16]


def git_commit():
    try:
        out = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=10)
        return out.stdout.strip()
    except Exception:
        return ""


def classify(tgt, entries):
    """返回 (new, same, diff, local, broken)；每项是 dict。"""
    names = set(e["name"] for e in entries)
    new, same, diff, broken = [], [], [], []
    for e in entries:
        n = e["name"]
        d = os.path.join(tgt, n)
        p = os.path.join(d, "SKILL.md")
        lp = os.path.join(LIB, n, "SKILL.md")
        lib_sha = sha16(lp)
        if not os.path.isdir(d):
            new.append({"name": n, "lib_sha": lib_sha})
        elif not os.path.isfile(p):
            broken.append({"name": n, "lib_sha": lib_sha})
        else:
            local_sha = sha16(p)
            if local_sha == lib_sha:
                same.append({"name": n, "sha": lib_sha})
            else:
                diff.append({"name": n, "lib_sha": lib_sha, "local_sha": local_sha})

    local = sorted(
        d for d in os.listdir(tgt)
        if os.path.isdir(os.path.join(tgt, d)) and d not in names and not d.startswith("_")
    )
    return new, same, diff, local, sorted(broken, key=lambda x: x["name"])


def cmd_selftest():
    """阴性/阳性样本：原样副本必为 SAME（哪怕换行不同），改过的必为 DIFF，独有的为 LOCAL。"""
    fails = []
    tmp = tempfile.mkdtemp(prefix="yd-reconcile-selftest-")
    try:
        entries = load_entries()
        names = sorted(e["name"] for e in entries)
        sample = names[0]
        tgt = os.path.join(tmp, "skills")
        os.makedirs(tgt)
        # (1) 原样副本（逐字节）→ SAME
        os.makedirs(os.path.join(tgt, sample))
        shutil.copyfile(os.path.join(LIB, sample, "SKILL.md"), os.path.join(tgt, sample, "SKILL.md"))
        # (2) 只有 CRLF 不同的副本 → SAME
        crlf_row = next((n for n in names[1:] if n != sample), None)
        os.makedirs(os.path.join(tgt, crlf_row))
        with open(os.path.join(LIB, crlf_row, "SKILL.md"), "rb") as fh:
            b = fh.read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        with open(os.path.join(tgt, crlf_row, "SKILL.md"), "wb") as fh:
            fh.write(b)
        # (3) 改过一行的同名副本 → DIFF
        diff_row = next((n for n in names[2:] if n not in (sample, crlf_row)), None)
        os.makedirs(os.path.join(tgt, diff_row))
        with open(os.path.join(LIB, diff_row, "SKILL.md"), "rb") as fh:
            b = fh.read()
        with open(os.path.join(tgt, diff_row, "SKILL.md"), "wb") as fh:
            fh.write(b + b"\n<!-- selftest diff -->\n")
        # (4) 独有目录 → LOCAL
        os.makedirs(os.path.join(tgt, "local-only-selftest"))
        with open(os.path.join(tgt, "local-only-selftest", "SKILL.md"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("---\nname: local-only\ndescription: x\n---\n")

        new, same, diff, local, _broken = classify(tgt, entries)
        same_names = set(x["name"] for x in same)
        diff_names = set(x["name"] for x in diff)
        if sample not in same_names:
            fails.append(f"原样副本被判 {('DIFF' if sample in diff_names else '其他')}（应 SAME）：{sample}")
        if crlf_row not in same_names:
            fails.append(f"仅 CRLF 不同的副本被判 DIFF（应 SAME）：{crlf_row}")
        if diff_row not in diff_names:
            fails.append(f"改过一行的副本未判 DIFF：{diff_row}")
        if "local-only-selftest" not in local:
            fails.append("独有目录未判 LOCAL：local-only-selftest")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if fails:
        for f in fails:
            print("FAIL", f)
        print("SELFTEST: FAIL")
        return 1
    print("SELFTEST: PASS（原样副本=SAME · CRLF 副本=SAME · 改过的=DIFF · 独有=LOCAL）")
    return 0


def main():
    ap = argparse.ArgumentParser(description="对账：你的技能目录 × 永乐大典 994 技能 → NEW/SAME/DIFF/LOCAL")
    ap.add_argument("--skills-dir", default="", help="你宿主的技能目录")
    ap.add_argument("--out", default="", help="把完整对账表写成 markdown 到这个路径（可选）")
    ap.add_argument("--json-out", default="", help="写成机器可读的对账快照（agent_fusion_check.py 要读它）")
    ap.add_argument("--selftest", action="store_true", help="跑分类自检（阴性/阳性样本）")
    a = ap.parse_args()

    if a.selftest:
        return cmd_selftest()
    if not a.skills_dir:
        ap.error("--skills-dir 必填（或传 --selftest）")

    tgt = os.path.abspath(os.path.expanduser(a.skills_dir))
    if not os.path.isdir(tgt):
        print(f"目标目录不存在：{tgt}")
        return 2

    entries = load_entries()
    new, same, diff, local, broken = classify(tgt, entries)

    print(f"对账：{tgt}")
    print(f"  NEW   库里有、你没有      {len(new)}   → 直接装：python tools/agent_install.py --skills-dir <同上>")
    print(f"  SAME  同名、内容一样      {len(same)}   → 跳过")
    print(f"  DIFF  同名、内容不同      {len(diff)}   → 别覆盖：读两遍 + 融（40-methods/技能融合法.md）")
    print(f"  LOCAL 你有、库里没有      {len(local)}   → 保留")
    if broken:
        print(f"  （另有 {len(broken)} 个同名目录缺 SKILL.md → 看 --out 报告）")
    for title, lst in (("NEW", new), ("DIFF", diff)):
        if lst:
            print(f"  {title} 前 20：{', '.join(x['name'] for x in lst[:20])}")

    if a.out:
        lines = ["# 融合对账表（agent_reconcile.py 生成）", "",
                 f"- 技能目录：`{tgt}`",
                 f"- 对照：`10-skills/技能库/` 994 个技能",
                 f"- NEW {len(new)} · SAME {len(same)} · DIFF {len(diff)} · LOCAL {len(local)}", ""]
        lines += ["## NEW（库里有、你没有）→ 直接装", ""] + [f"- {x['name']}" for x in new] + [""]
        lines += ["## DIFF（同名、内容不同）→ 别覆盖，读两遍再融", ""] + [f"- {x['name']}" for x in diff] + [""]
        lines += ["## LOCAL（你有、库里没有）→ 保留", ""] + [f"- {x}" for x in local] + [""]
        lines += ["## SAME（同名同内容）→ 跳过", ""] + [f"- {x['name']}" for x in same] + [""]
        if broken:
            lines += ["## 同名目录但缺 SKILL.md", ""] + [f"- {x['name']}" for x in broken] + [""]
        od = os.path.dirname(os.path.abspath(a.out))
        if od:
            os.makedirs(od, exist_ok=True)
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")

    if a.json_out:
        snap = {
            "tool": "agent_reconcile",
            "version": 2,
            "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "library_commit": git_commit(),
            "skills_dir": tgt,
            "total": len(entries),
            "counts": {"NEW": len(new), "SAME": len(same), "DIFF": len(diff),
                       "LOCAL": len(local), "BROKEN": len(broken)},
            "new": new, "same": same, "diff": diff, "local": local, "broken": broken,
        }
        jd = os.path.dirname(os.path.abspath(a.json_out))
        if jd:
            os.makedirs(jd, exist_ok=True)
        with open(a.json_out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(snap, f, ensure_ascii=False, indent=1)
            f.write("\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
