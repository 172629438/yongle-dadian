# -*- coding: utf-8 -*-
"""selfdrive.py —— 不依赖平台的任务自驱内核：目标锚 / 清单 / 记账 / 验收 / 收口。

来源：本文件为原创 · 2026-12-14。

为什么需要它：
「读完这个库」这种任务跨很多轮。没有自驱时，agent 会在三种方式上失败——
失忆（新轮次不知道上轮做到哪）、失证（说做完了但拿不出证据）、失信（判断只在脑子里）。
平台自带的 task_driver 能解决，但不是每个 agent 都有。这个脚本给的是同一套东西的
最小可实现版本：一个 JSON 状态文件 + 六个子命令，只依赖 Python 标准库。

它对应《01-core/rules/12-自驱合同.md》的几条：清单=合同 / 每步记账 / 三态验收 / 收口要交代。
（注意：不是 `40-methods/任务自驱七部件.md` 的七件——那是另一套流水线口径：
 目标锚 / 清单 / 纪律 / 审查 / 同步 / 发布 / 台账。）
在本脚本里落成 6 个动作：
  目标锚  → init --goal / --done-when
  清单    → plan add / done
  记账    → done --note（每步留一行）
  验收    → init --accept / check
  收口    → finish（逐项 verdict + 升维交代）
  续跑    → status --next（输出下一轮该做什么）

用法（在一个任务目录里）：
  python tools/selfdrive.py init --goal "读完全库 L1" \\
      --ambition "读完 183 篇之后能说出跨篇冲突/重复/最薄层，不是只 mark 完" \\
      --done-when "L1 183/183 且抽 3 篇能复述核心判据" \\
      --accept "L1 全部 mark" --accept "抽 3 篇复述通过" --accept "账本 stat 贴进报告"
  # --ambition（升维目标 / 满分线）可选：把用户目标沿同一根评价轴推到极致的那句话（v2.11 升维线）

  python tools/selfdrive.py plan add "读 01-core 全层（28 篇）"
  python tools/selfdrive.py plan add "读 40-methods（41 篇）"

  python tools/selfdrive.py start 1
  python tools/selfdrive.py done 1 --note "28 篇读完，mark 完"

  python tools/selfdrive.py check 1 --pass --evidence "reading_ledger stat 报 L1 183/183"
  python tools/selfdrive.py check 2 --uncertain --evidence "抽了 3 篇，第 2 篇复述不全" \\
      --limitation "第 2 篇需要重读"

  python tools/selfdrive.py status
  python tools/selfdrive.py finish --ambition-result 达成

判据：
  finish 只有在这几条全满足时才输出「可以收工」——
    ① 所有验收项都有 verdict（没有空着的）
    ② 没有 failed
    ③ 计划里没有未完成的步骤（或被显式标为 skip）
    ④ 立了升维目标（--ambition）的，必须交代 --ambition-result：达成 / 部分达成 / 未达成
  否则列出缺口，退出码 1。
"""
import argparse
import json
import os
import sys
from datetime import datetime

STATE_NAME = ".selfdrive.json"


def now():
    return datetime.now().isoformat(timespec="seconds")


def load(path=STATE_NAME):
    if not os.path.exists(path):
        print(f"没有自驱状态文件（{path}）。先跑 init。", file=sys.stderr)
        return None
    return json.load(open(path, encoding="utf-8"))


def save(d, path=STATE_NAME):
    json.dump(d, open(path, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)


def cmd_init(a):
    d = {
        "goal": a.goal,
        "ambition": getattr(a, "ambition", "") or "",
        "done_when": a.done_when or "",
        "created": now(),
        "plan": [],
        "acceptance": [{"n": i + 1, "text": t, "verdict": None,
                        "evidence": "", "limitation": ""}
                       for i, t in enumerate(a.accept or [])],
        "log": [],
    }
    save(d)
    print(f"自驱已武装：{len(d['acceptance'])} 项验收")
    print(f"目标：{d['goal']}")
    if d["ambition"]:
        print(f"升维目标（满分线）：{d['ambition']}")
    if d["done_when"]:
        print(f"完成判据：{d['done_when']}")
    print("\n下一步：python tools/selfdrive.py plan add \"第一步做什么\"")
    return 0


def cmd_plan(a):
    d = load()
    if not d:
        return 2
    if a.action == "add":
        for t in a.items:
            d["plan"].append({"step": len(d["plan"]) + 1, "text": t,
                              "status": "todo", "note": "", "ts": ""})
        save(d)
        print(f"计划已加到 {len(d['plan'])} 步")
    elif a.action == "list":
        for p in d["plan"]:
            mark = {"todo": " ", "doing": ">", "done": "x", "skip": "-"}[p["status"]]
            print(f"  [{mark}] {p['step']}. {p['text']}" + (f"   ← {p['note']}" if p["note"] else ""))
    return 0


def _step(d, n):
    for p in d["plan"]:
        if p["step"] == n:
            return p
    return None


def cmd_start(a):
    d = load()
    if not d:
        return 2
    p = _step(d, a.step)
    if not p:
        print(f"没有第 {a.step} 步", file=sys.stderr)
        return 2
    p["status"] = "doing"
    p["ts"] = now()
    save(d)
    print(f"开始第 {a.step} 步：{p['text']}")
    return 0


def cmd_done(a):
    d = load()
    if not d:
        return 2
    p = _step(d, a.step)
    if not p:
        print(f"没有第 {a.step} 步", file=sys.stderr)
        return 2
    p["status"] = "skip" if a.skip else "done"
    p["note"] = a.note or p["note"]
    p["ts"] = now()
    if a.note:
        d["log"].append({"ts": now(), "step": a.step, "note": a.note})
    save(d)
    if a.note:
        print(f"第 {a.step} 步已标记，留痕已记")
    else:
        print(f"第 {a.step} 步已标记")
    left = [x for x in d["plan"] if x["status"] in ("todo", "doing")]
    print(f"还剩 {len(left)} 步")
    return 0


def cmd_check(a):
    d = load()
    if not d:
        return 2
    target = None
    for it in d["acceptance"]:
        if it["n"] == a.n:
            target = it
            break
    if not target:
        print(f"没有第 {a.n} 项验收", file=sys.stderr)
        return 2
    v = "passed" if a.passed else ("uncertain" if a.uncertain else "failed")
    target["verdict"] = v
    target["evidence"] = a.evidence or ""
    if a.limitation:
        target["limitation"] = a.limitation
    save(d)
    print(f"验收 {a.n} = {v}")
    if v == "uncertain" and not a.limitation:
        print("  提醒：uncertain 必须写 --limitation，否则等于没给结论", file=sys.stderr)
    return 0


def cmd_status(a):
    d = load()
    if not d:
        return 2
    print(f"目标：{d['goal']}")
    if d.get("ambition"):
        print(f"升维目标（满分线）：{d['ambition']}")
    if d["done_when"]:
        print(f"完成判据：{d['done_when']}")
    done = sum(1 for p in d["plan"] if p["status"] in ("done", "skip"))
    print(f"\n计划 {done}/{len(d['plan'])}")
    for p in d["plan"]:
        mark = {"todo": " ", "doing": ">", "done": "x", "skip": "-"}[p["status"]]
        print(f"  [{mark}] {p['step']}. {p['text']}")
    print(f"\n验收 {sum(1 for i in d['acceptance'] if i['verdict'])}/{len(d['acceptance'])} 已有结论")
    for it in d["acceptance"]:
        print(f"  [{it['verdict'] or '?':<9}] {it['n']}. {it['text']}")

    if a.next:
        todo = [p for p in d["plan"] if p["status"] in ("todo", "doing")]
        print("\n=== 下一轮该做的 ===")
        if todo:
            nxt = todo[0]
            print(f"第 {nxt['step']} 步：{nxt['text']}")
            print("做完后：python tools/selfdrive.py done %d --note \"做了什么的简短记录\"" % nxt["step"])
            if d.get("ambition"):
                print("【升维线】这一步：60 分的做法是交差，100 分的做法是什么？——" + d["ambition"])
        else:
            miss = [i for i in d["acceptance"] if not i["verdict"]]
            if miss:
                print(f"计划已走完，但还有 {len(miss)} 项验收没结论：")
                for it in miss[:3]:
                    print(f"  验收 {it['n']}：{it['text']}")
            else:
                print("计划与验收都齐了 —— 跑 finish 收工。")
    return 0


def cmd_finish(a):
    d = load()
    if not d:
        return 2
    problems = []
    if not d["acceptance"]:
        problems.append("没有验收清单——init 时至少给一个 --accept（空验收不能让收工真空通过）")
    no_verdict = [i for i in d["acceptance"] if not i["verdict"]]
    if no_verdict:
        problems.append(f"{len(no_verdict)} 项验收没有结论：" +
                        "、".join(str(i["n"]) for i in no_verdict))
    failed = [i for i in d["acceptance"] if i["verdict"] == "failed"]
    if failed:
        problems.append("有 failed 项：" + "、".join(str(i["n"]) for i in failed))
    unsure = [i for i in d["acceptance"] if i["verdict"] == "uncertain" and not i["limitation"]]
    if unsure:
        problems.append("uncertain 但没写 limitation：" +
                        "、".join(str(i["n"]) for i in unsure))
    unclosed = [p for p in d["plan"] if p["status"] in ("todo", "doing")]
    if unclosed:
        problems.append(f"{len(unclosed)} 步未完成（做完或标 skip）：" +
                        "、".join(str(p["step"]) for p in unclosed))
    amb_res = getattr(a, "ambition_result", None)
    if d.get("ambition") and not amb_res:
        problems.append("立了升维目标（ambition）——收工必须交代 --ambition-result：达成 / 部分达成 / 未达成")
    if amb_res:
        d["ambition_result"] = amb_res

    print("=== 收口核对 ===")
    print(f"计划：{sum(1 for p in d['plan'] if p['status'] in ('done','skip'))}/{len(d['plan'])}")
    for it in d["acceptance"]:
        ev = f" — {it['evidence']}" if it["evidence"] else ""
        lim = f"（局限：{it['limitation']}）" if it["limitation"] else ""
        print(f"  [{it['verdict'] or '?':<9}] {it['n']}. {it['text']}{ev}{lim}")

    if problems:
        print("\n不能收工：")
        for p in problems:
            print("  - " + p)
        return 1

    if amb_res:
        save(d)
    print("\n可以收工。四项都齐：目标 / 清单全闭 / 验收全有结论 / 无 failed。")
    if d.get("ambition"):
        print(f"升维：{d['ambition_result']}")
    print("把上面的验收行连同 evidence 一起贴进交付正文——那是这次任务的凭据。")
    return 0


def main():
    ap = argparse.ArgumentParser(description="不依赖平台的任务自驱内核")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("init")
    p.add_argument("--goal", required=True)
    p.add_argument("--ambition", default="")
    p.add_argument("--done-when", default="")
    p.add_argument("--accept", action="append")

    p = sub.add_parser("plan")
    p.add_argument("action", choices=["add", "list"])
    p.add_argument("items", nargs="*")

    p = sub.add_parser("start"); p.add_argument("step", type=int)
    p = sub.add_parser("done"); p.add_argument("step", type=int)
    p.add_argument("--note", default=""); p.add_argument("--skip", action="store_true")

    p = sub.add_parser("check"); p.add_argument("n", type=int)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--pass", dest="passed", action="store_true")
    g.add_argument("--fail", dest="failed", action="store_true")
    g.add_argument("--uncertain", action="store_true")
    p.add_argument("--evidence", default="")
    p.add_argument("--limitation", default="")

    p = sub.add_parser("status"); p.add_argument("--next", action="store_true")
    p = sub.add_parser("finish")
    p.add_argument("--ambition-result", dest="ambition_result",
                   choices=["达成", "部分达成", "未达成"], default=None)

    args = ap.parse_args()
    fn = {"init": cmd_init, "plan": cmd_plan, "start": cmd_start, "done": cmd_done,
          "check": cmd_check, "status": cmd_status, "finish": cmd_finish}.get(args.cmd)
    if not fn:
        ap.print_help()
        return 2
    return fn(args)


if __name__ == "__main__":
    sys.exit(main())
