#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent_fusion_check.py — 融合验收：把「我融了」变成机器看得到的凭据（00-融合升级 第 6 步）

**本文件为原创 · 2026-12-16。**

为什么需要它（库主人 2026-12-15 的观察）：别的 agent 拿到「请全面深度学习该仓库」后，
大多只是翻了翻——口头说「学完了/融合了」，没有一个判据能证伪。本工具就是那个判据。

它读三样东西：
  --skills-dir  你的技能目录
  --report      agent_reconcile.py --json-out 生成的 FUSION-REPORT.json（第 2 步的冻结快照）
  --log         FUSION-LOG.md（你写的融合账本；表头要有「资产 / 对账类 / 处置 / 依据」）

逐项核：NEW 真装了（哈希与库一致）· DIFF 有账且处置可核（写「融合」就必须和两边都不同）·
LOCAL 还在。全过 → FUSION: OK（exit 0）；否则列出缺口（exit 1）。

用法：
  python tools/agent_fusion_check.py --skills-dir <你的技能目录> \
      --report <仓库外>/FUSION-REPORT.json --log <仓库外>/FUSION-LOG.md
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

MERGE_WORDS = ("融合", "合并", "并成", "merge", "整合")
KEEP_WORDS = ("保留", "keep", "留用", "不动", "暂留")
RETIRE_WORDS = ("退役", "retire", "删除", "删掉", "下线")


def sha16(path):
    with open(path, "rb") as fh:
        data = fh.read().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()[:16]


def clean(cell):
    return cell.replace("`", "").replace("**", "").strip()


def parse_log(path):
    """解析 FUSION-LOG.md 的 markdown 表 → [{资产, 对账类, 处置, 依据}]（可多张表）。"""
    rows = []
    if not os.path.isfile(path):
        return rows
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    header = None
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            if any("资产" in c for c in cells) and any("处置" in c for c in cells):
                header = cells
            continue
        if set("".join(cells)) <= set("-: "):
            continue

        def col(*keys):
            for i, h in enumerate(header):
                if any(k in h for k in keys):
                    return clean(cells[i]) if i < len(cells) else ""
            return ""

        rows.append({"asset": col("资产", "技能"), "cls": col("对账类", "类"),
                     "decide": col("处置", "决定"), "why": col("依据", "理由", "证据")})
    return rows


def row_for(rows, name):
    for r in rows:
        if name and re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", r["asset"]):
            return r
    return None


def main():
    ap = argparse.ArgumentParser(description="融合验收：核 NEW 装没装、DIFF 有没有真融、LOCAL 在不在")
    ap.add_argument("--skills-dir", required=True)
    ap.add_argument("--report", required=True, help="agent_reconcile.py --json-out 写出的 FUSION-REPORT.json")
    ap.add_argument("--log", required=True, help="FUSION-LOG.md")
    a = ap.parse_args()

    tgt = os.path.abspath(os.path.expanduser(a.skills_dir))
    if not os.path.isdir(tgt):
        print(f"技能目录不存在：{tgt}")
        return 2
    if not os.path.isfile(a.report):
        print(f"找不到对账快照：{a.report}\n先跑：python tools/agent_reconcile.py --skills-dir <同上> --json-out <该路径>")
        return 2
    if not os.path.isfile(a.log):
        print(f"找不到融合账本：{a.log}\n先写 FUSION-LOG.md（模板见 00-融合升级.md 第 5 步）")
        return 1

    with open(a.report, encoding="utf-8") as fh:
        rep = json.load(fh)
    new = rep.get("new", [])
    diff = rep.get("diff", [])
    local = rep.get("local", [])
    rows = parse_log(a.log)

    gaps = []

    def local_sha(n):
        p = os.path.join(tgt, n, "SKILL.md")
        return sha16(p) if os.path.isfile(p) else ""

    # 1) NEW：装到位，且与库内同一份
    new_ok = 0
    for x in new:
        if local_sha(x["name"]) == x["lib_sha"]:
            new_ok += 1
        else:
            gaps.append(f"NEW 未装/版本不符：{x['name']}")

    # 2) DIFF：有账，处置与依据可核
    diff_logged, diff_valid = 0, 0
    for x in diff:
        r = row_for(rows, x["name"])
        if not r:
            gaps.append(f"DIFF 没写进 FUSION-LOG：{x['name']}")
            continue
        diff_logged += 1
        d, why = r["decide"], r["why"]
        if len(r["asset"]) < 2 or not d or len(why) < 6:
            gaps.append(f"DIFF 处置/依据不完整：{x['name']}")
            continue
        if any(w.lower() in d.lower() for w in MERGE_WORDS):
            cur = local_sha(x["name"])
            if cur and cur not in (x["lib_sha"], x["local_sha"]):
                diff_valid += 1
            else:
                gaps.append(f"DIFF 写了融合但文件没变（仍是旧版或库版）：{x['name']}")
        elif any(w.lower() in d.lower() for w in KEEP_WORDS):
            if local_sha(x["name"]):
                diff_valid += 1
            else:
                gaps.append(f"DIFF 写了保留但文件不见了：{x['name']}")
        elif any(w.lower() in d.lower() for w in RETIRE_WORDS):
            if not os.path.isdir(os.path.join(tgt, x["name"])):
                diff_valid += 1
            else:
                gaps.append(f"DIFF 写了退役但目录还在：{x['name']}")
        else:
            gaps.append(f"DIFF 处置无法判定（{d!r}）：{x['name']}")

    # 3) LOCAL：不许为对账好看删掉
    local_ok = 0
    for x in local:
        n = x if isinstance(x, str) else x.get("name", "")
        if os.path.isdir(os.path.join(tgt, n)):
            local_ok += 1
        else:
            gaps.append(f"LOCAL 不见了（你的独有资产，不该删）：{n}")

    print(f"融合验收 · {tgt}")
    print(f"  对账快照：{os.path.basename(a.report)}（commit {rep.get('library_commit', '?')}；"
          f"NEW {len(new)} · SAME {rep.get('counts', {}).get('SAME', '?')} · DIFF {len(diff)} · LOCAL {len(local)}）")
    print(f"  NEW 已装           {new_ok}/{len(new)}")
    print(f"  DIFF 有账          {diff_logged}/{len(diff)}")
    print(f"  DIFF 处置可核      {diff_valid}/{len(diff)}")
    print(f"  LOCAL 保留         {local_ok}/{len(local)}")
    if gaps:
        print(f"  缺口 {len(gaps)} 条：")
        for g in gaps[:40]:
            print("    - " + g)
        if len(gaps) > 40:
            print(f"    …另有 {len(gaps) - 40} 条")
        print("FUSION: FAIL")
        return 1
    print("FUSION: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
