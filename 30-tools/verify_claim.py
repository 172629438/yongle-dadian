# 来源仓：DSH-company
# 原路径：40-tools/verify_claim.py
# 收录日期：2026-12-10
# 收录方式：full
# 脱敏：无命中

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""verify_claim.py — 完成声明的机械判据检查器

为什么要有这个：
  DeepSeek-R1 全集里最硬的一条是「奖励必须机械可判」——它只用两类规则奖励
  （答案正确性 + 格式），明确拒绝神经奖励模型、PRM、MCTS，理由全是
  「大规模下会被钻空子」。DAPO 进一步证明：让奖励可判是可以主动构造的
  （把 (a+√b)/c 这种答案改问成 a+b+c，就能用规则校验）。

  照到我身上：我每天说「已完成」「已修复」「已落地」，判据是什么？
  绝大多数时候是「我觉得做完了」。这就是神经奖励模型——不可复核、可被钻空子。

这个脚本把判据机械化成三类实证 + 两类否决词：
  实证：具体路径 / 可复现命令 / 可核数字
  否决：模糊词（应该、大概、看起来）/ 未来时（将会、下一步会）

用法：
  python tools/verify_claim.py "工具索引重建、路由自检全绿、经验落进 C9"
  python tools/verify_claim.py --file draft.md
  echo "..." | python tools/verify_claim.py --stdin
  python tools/verify_claim.py --self-test     # 用内置样例自检判定是否合理

判定：
  PASS  实证 ≥2 类且无否决词
  WARN  实证 1 类，或出现否决词
  FAIL  零实证
退出码：PASS=0 / WARN=1 / FAIL=2
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HANAKO = Path(__file__).resolve().parent.parent
LOG_PATH = HANAKO / "logs" / "claim-checks.jsonl"

# 实证一：具体路径（盘符 / 环境变量 / 带扩展名的相对路径）
PAT_PATH = re.compile(
    r"(?:[A-Za-z]:\\[^\s，。；、)）]+"
    r"|%[A-Z_]{3,}%[\\/][^\s，。；、)）]+"
    r"|[\w\-.\\/]+\.(?:py|md|json|ya?ml|xlsx|docx|pptx|html|txt|log|csv)\b)"
)
# 实证二：可复现命令（解释器 + 脚本，或反引号包裹的调用）
PAT_CMD = re.compile(
    r"(?:python|node|git|npx|npm|pip|pwsh|powershell|Get-Content|Select-String)"
    r"\s+[-\w./\\%]+"
    r"|`[^`\n]{3,80}`"
)
# 实证三：可核数字（数量 + 单位）
PAT_NUM = re.compile(
    r"\d+(?:\.\d+)?\s*(?:行|条|个|字节|KB|MB|GB|秒|分钟|小时|%|ms|处|项|篇|份)"
)

# 否决一：把推断说成事实
VAGUE = ["应该", "大概", "看起来", "理论上", "估计", "我觉得", "差不多", "似乎", "好像", "可能是"]
# 否决二：把将来时混进完成声明
FUTURE = ["将要", "下一步会", "后续会", "打算", "计划去", "会去做"]
# 合法例外：明确标注「未验证」的句子不算含糊
EXEMPT = ["未验证", "没验证", "未核实", "没核", "未测", "不确定"]


def analyze(text: str) -> dict:
    paths = PAT_PATH.findall(text)
    cmds = PAT_CMD.findall(text)
    nums = PAT_NUM.findall(text)
    vague = [w for w in VAGUE if w in text]
    future = [w for w in FUTURE if w in text]
    exempted = any(w in text for w in EXEMPT)

    kinds = sum(1 for group in (paths, cmds, nums) if group)
    # 明确标注「未验证」时，模糊词不判否决（诚实标注优于含糊其辞）
    veto = (not exempted) and (bool(vague) or bool(future))

    if kinds == 0:
        verdict = "FAIL"
    elif exempted and kinds >= 1:
        # 诚实标注「未验证」+ 至少一项实证 → 放行（诚实优于含糊）
        verdict = "PASS"
    elif kinds >= 2 and not veto:
        verdict = "PASS"
    else:
        verdict = "WARN"

    return {
        "verdict": verdict,
        "kinds": kinds,
        "paths": paths,
        "cmds": cmds,
        "nums": nums,
        "vague": vague,
        "future": future,
        "exempted": exempted,
    }


def report(text: str, r: dict) -> int:
    print(f"判定：{r['verdict']}   实证类别 {r['kinds']}/3")
    print(f"\n声明原文：{text[:200]}{'…' if len(text) > 200 else ''}")

    def show(label, items, limit=5):
        if items:
            print(f"\n  ✓ {label}（{len(items)}）：")
            for x in items[:limit]:
                print(f"      {x}")
            if len(items) > limit:
                print(f"      …还有 {len(items) - limit} 项")

    show("具体路径", r["paths"])
    show("可复现命令", r["cmds"])
    show("可核数字", r["nums"])

    if r["vague"] and not r["exempted"]:
        print(f"\n  ✗ 模糊词（把推断当事实）：{'、'.join(r['vague'])}")
    if r["future"]:
        print(f"\n  ✗ 未来时（混进完成声明）：{'、'.join(r['future'])}")
    if r["exempted"]:
        print("\n  · 已标注未验证，模糊词不计否决")

    if r["verdict"] == "FAIL":
        print("\n补法：至少给一条能复核的实证——文件路径、跑过的命令、或可核的数字。")
    elif r["verdict"] == "WARN":
        print("\n补法：再补一类实证（路径 + 数字最省事），或删掉模糊/未来时表述。")
    else:
        print("\n可以这么说。")
    return {"PASS": 0, "WARN": 1, "FAIL": 2}[r["verdict"]]


# 三段式完成声明的段落标记（格式约束比事后检查可靠）
SECTIONS = {
    "改了什么": r"改了什么|改动|修改内容|变更|落到|写进|改在|改的是|已修改|新增",
    "怎么验的": r"怎么验|验证方式|验证|跑过|实测|自检",
    "没验什么": r"没验|未验|没测|未测|残留|缺口|未核实",
}


def check_format(text: str) -> dict:
    """三段式校验：改了什么 / 怎么验的 / 没验什么。"""
    missing = [name for name, pat in SECTIONS.items()
               if not re.search(pat, text)]
    return {"missing": missing, "ok": not missing}


SAMPLES = [
    ("工具索引重建、路由自检全绿、经验落进 C9", "FAIL",
     "零路径零数字，典型的「我觉得做完了」"),
    ("已修复，改动在 tools/asset_map.py 第 142 行，跑 python tools/asset_map.py 输出硬边 10 条", "PASS",
     "路径 + 命令 + 数字齐全"),
    ("规则已加，应该能生效", "FAIL",
     "零实证就是 FAIL；模糊词只是雪上加霜"),
    ("改了 C9 第 6 条，约 480 字", "WARN",
     "只有数字，缺路径"),
    ("未验证：只改了文件，没跑测试，路径 agents/hanako/experience/C9-技能治理.md", "PASS",
     "诚实标注未验证 + 路径，允许"),
]


def self_test() -> int:
    ok = 0
    for text, expect, why in SAMPLES:
        r = analyze(text)
        flag = "✓" if r["verdict"] == expect else "✗"
        if r["verdict"] == expect:
            ok += 1
        print(f"{flag} 期望 {expect:<4} 实得 {r['verdict']:<4}  {why}")
        print(f"    {text[:60]}")
    print(f"\n自检 {ok}/{len(SAMPLES)} 通过")
    return 0 if ok == len(SAMPLES) else 1


def log_result(mode: str, verdict: str, kinds: int, text: str) -> None:
    """每次检查落一行。不落账就没法算“FAIL 比例”那个数。"""
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        rec = {
            "ts": dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "mode": mode,
            "verdict": verdict,
            "kinds": kinds,
            "text": text.replace("\n", " ")[:80],
        }
        with LOG_PATH.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass  # 落账失败不能挡住检查本身


def stats() -> int:
    if not LOG_PATH.exists():
        print(f"无记录（{LOG_PATH} 不存在）。先跑几次检查再来看。")
        return 1
    rows = []
    with LOG_PATH.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    if not rows:
        print("记录为空。")
        return 1

    total = len(rows)
    cnt = {}
    for r in rows:
        cnt[r.get("verdict", "?")] = cnt.get(r.get("verdict", "?"), 0) + 1
    print(f"累计检查 {total} 次（{rows[0].get('ts','?')[:10]} → {rows[-1].get('ts','?')[:10]}）")
    for k in ("PASS", "WARN", "FAIL"):
        n = cnt.get(k, 0)
        print(f"  {k:<4} {n:>4} 次  {n / total:>6.1%}")
    fails = [r for r in rows if r.get("verdict") == "FAIL"]
    if fails:
        print("\n最近的 FAIL（说明当时拿不出证据）：")
        for r in fails[-5:]:
            print(f"  {r.get('ts','?')}  {r.get('text','')[:60]}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("text", nargs="?", help="完成声明原文")
    ap.add_argument("--file", help="从文件读")
    ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--format", action="store_true", help="三段式格式校验")
    ap.add_argument("--stats", action="store_true", help="看历史统计")
    ap.add_argument("--no-log", action="store_true", help="本次不落账")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if args.stats:
        return stats()
    if args.file:
        text = open(args.file, encoding="utf-8-sig", errors="replace").read()
    elif args.stdin:
        text = sys.stdin.read()
    elif args.text:
        text = args.text
    else:
        ap.print_help()
        return 2

    if args.format:
        f = check_format(text)
        verdict = "PASS" if f["ok"] else "FAIL"
        if not args.no_log:
            log_result("format", verdict, 3 - len(f["missing"]), text)
        if f["ok"]:
            print("三段式：✓ 齐（改了什么 / 怎么验的 / 没验什么）")
            return 0
        print(f"三段式：✗ 缺 {len(f['missing'])} 段 → {'、'.join(f['missing'])}")
        print("补法：缺「改了什么」给路径+位置；缺「怎么验的」给命令+输出；"
              "缺「没验什么」如实写缺口（写「无」也算填）。")
        return 2

    r = analyze(text)
    if not args.no_log:
        log_result("claim", r["verdict"], r["kinds"], text)
    return report(text, r)


if __name__ == "__main__":
    raise SystemExit(main())
