# -*- coding: utf-8 -*-
"""reading_ledger.py —— 读库进度账本：让「我读了多少」变成机器可核的数字。

来源：本文件为原创 · 2026-12-14。

为什么需要它：
这个库有 2 万多个文件。任何 agent 一口气读不完，而读不完时它会**悄悄降级**成
抽样、目录复述、首尾阅读——这三种都不会报错，也不会有人发现。
唯一能拦住的办法是：把「读了哪些」写成一份机器能核的账本，
读完才算 mark，没 mark 的一律当没读。

三级分级（不是所有文件都同等对待）：
  L1 必读 —— 本库原创的 md（判据、方法、经验、案例），一个不能少
  L2 应读 —— 994 个技能的 SKILL.md（正文，读完能说清它教什么）
  L3 选读 —— 技能自带的 references / assets / scripts（用到哪个读哪个）

用法：
  python tools/reading_ledger.py init                 # 建账本（扫全库，按三级分类）
  python tools/reading_ledger.py stat                 # 看进度
  python tools/reading_ledger.py next -n 20           # 给出下一批该读的文件
  python tools/reading_ledger.py next -n 20 --level 1 # 只给 L1
  python tools/reading_ledger.py mark <相对路径> [--note "一句话总结"]
  python tools/reading_ledger.py mark-batch < batch.txt   # 每行：路径 或 路径<TAB>一句话总结
  python tools/reading_ledger.py verify               # 交付前判据：L1 全读完才算过

判据：
  `verify` 退出码 0 = L1 100% + L2 ≥ 90%；否则 1，并列出还差多少。
  这个判据是给**审查别人的人**用的：他先跑你自己的账本，再抽查三个 mark 过的文件
  问「这一条讲了什么」——答不出就是作假。
"""
import argparse
import json
import os
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "_reading_ledger.json")

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "_variants", ".github"}
# 2026-12-24：.github（workflow / issue 模板 / PR 模板）是仓务，不是学习材料，不入账本。
# 不读的：账本自己、生成物、技能库的机器清单
SKIP_FILES = {"_reading_ledger.json", "_deps.json", "_manifest.json"}

L1_DIRS = ("01-core", "20-experience", "40-methods", "50-cases", "60-patterns", "90-meta")
L1_ROOT = {"README.md", "INDEX.md", "QUICKSTART.md", "00-START.md", "00-必修课.md",
           "00-一键学习.md", "00-融合升级.md", "00-自驱系统.md", "CONTRIBUTING.md", "AGENTS.md"}


def classify(rel):
    """返回 1 / 2 / 3，或 None（不读）。"""
    base = os.path.basename(rel)
    if base in SKIP_FILES:
        return None
    parts = rel.split("/")
    # 2026-12-16（应 R-16）：95-feedback/inbox/ 的外来审查报告不是学习材料，不算入账本
    # 2026-12-24：已处理/ 下的归档报告同口径（inbox→已处理 搬家不改账本）
    if parts[0] == "95-feedback" and len(parts) >= 3 and parts[1] in ("inbox", "已处理") and base != "README.md":
        return None
    if parts[0] == "10-skills":
        if len(parts) >= 3 and parts[1] == "技能库":
            if base == "SKILL.md":
                return 2
            if base == "DEPENDENCIES.md":
                return 2      # 依赖也要读：不知道装什么就用不了
            if base in ("README.md",) and len(parts) == 3:
                return 2
            return 3
        return 1              # 10-skills 自己的入口文档属 L1
    if parts[0] in L1_DIRS:
        return 1
    if len(parts) == 1 and base in L1_ROOT:
        return 1
    if parts[0] in ("70-external", "95-feedback", "30-tools"):
        return 1
    return 3


def scan():
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if not f.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, "/")
            lv = classify(rel)
            if lv:
                out.append((rel, lv))
    return sorted(out)


def load():
    if not os.path.exists(LEDGER):
        print("账本不存在。先跑：python tools/reading_ledger.py init", file=sys.stderr)
        return None
    return json.load(open(LEDGER, encoding="utf-8"))


def save(d):
    json.dump(d, open(LEDGER, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)


def cmd_init(args):
    files = scan()
    d = {
        "created": datetime.now().isoformat(timespec="seconds"),
        "note": "L1 必读 / L2 技能正文 / L3 参考资料。verify 要求 L1 100% + L2≥90%",
        "files": {rel: {"level": lv, "done": False, "ts": None, "note": ""} for rel, lv in files},
    }
    save(d)
    from collections import Counter
    c = Counter(lv for _, lv in files)
    print(f"账本已建：{len(files)} 个 md")
    for lv in (1, 2, 3):
        print(f"  L{lv}: {c.get(lv, 0)}")
    return 0


def cmd_rescan(args):
    """把账本与当前磁盘对齐：**保留已读进度**，补新增文件、去掉已不存在的。

    为什么需要：`init` 是全量重建，会把 done 全部清零——不能拿它做「库变了」的例行操作。
    但库每天在加文件（2026-12-14 实测：账本建完之后又加了 6 篇 L1、删了 1 篇 L3），
    不重扫的话新文件永远不会出现在 next 里，等于「不在账本 = 永不必读」。

    判据：重扫后账本条数 == len(scan())；对不上就是 bug。
    """
    d = load()
    if not d:
        return 2
    cur = dict(scan())
    old = d["files"]
    added = [k for k in cur if k not in old]
    gone = [k for k in old if k not in cur]
    for k in added:
        old[k] = {"level": cur[k], "done": False, "ts": None, "note": ""}
    for k in gone:
        del old[k]
    d["files"] = dict(sorted(old.items()))
    d["rescanned"] = datetime.now().isoformat(timespec="seconds")
    save(d)
    print(f"重扫：补入 {len(added)} 条，移除 {len(gone)} 条，账本 {len(d['files'])} 条")
    for k in added[:50]:
        print(f"  + L{cur[k]}  {k}")
    for k in gone[:50]:
        print(f"  - {k}")
    return 0


def cmd_stat(args):
    d = load()
    if not d:
        return 2
    from collections import Counter
    tot, done = Counter(), Counter()
    for v in d["files"].values():
        tot[v["level"]] += 1
        if v["done"]:
            done[v["level"]] += 1
    print("读库进度")
    for lv in (1, 2, 3):
        t, k = tot.get(lv, 0), done.get(lv, 0)
        pct = (k / t * 100) if t else 100
        bar = "█" * int(pct / 5) + "·" * (20 - int(pct / 5))
        print(f"  L{lv}  {bar}  {k}/{t}  {pct:.0f}%")
    allt, alld = sum(tot.values()), sum(done.values())
    print(f"  合计 {alld}/{allt} = {alld/allt*100 if allt else 0:.0f}%")
    return 0


def cmd_next(args):
    d = load()
    if not d:
        return 2
    items = [(rel, v) for rel, v in d["files"].items() if not v["done"]]
    if args.level:
        items = [(rel, v) for rel, v in items if v["level"] == args.level]
    items.sort(key=lambda x: (x[1]["level"], x[0]))
    if not items:
        print("这一级已经全部读完。")
        return 0
    print(f"下一批（{min(args.n, len(items))} 个，共剩 {len(items)})：")
    for rel, v in items[:args.n]:
        print(f"  L{v['level']}  {rel}")
    return 0


def cmd_mark(args):
    d = load()
    if not d:
        return 2
    rel = args.path.replace("\\", "/")
    if rel not in d["files"]:
        print(f"账本里没有这个文件：{rel}", file=sys.stderr)
        print("（路径相对库根写出，不带盘符）", file=sys.stderr)
        return 2
    d["files"][rel]["done"] = True
    d["files"][rel]["ts"] = datetime.now().isoformat(timespec="seconds")
    if args.note:
        d["files"][rel]["note"] = args.note
    save(d)
    print(f"已标记：{rel}")
    return 0


def cmd_mark_batch(args):
    """一次标记一批（从 stdin 读，一行一条：`路径` 或 `路径<TAB>一句话总结`）。

    2026-12-14 修两处静默失败（第一轮实跑撞出来的）：
      1. 首行带 UTF-8 BOM 时 strip() 去不掉，行首多一个 \ufeff 对不上账本键 → 首行被静默跳过。
         现在按 utf-8-sig 读 stdin 并再剥一次 BOM。
      2. 对不上账本的路径原来直接跳过不吭声 → 现在逐条列出并返回 1。
    教训：批量处理第一件要核的不是「处理了多少」，是「第一个有没有被处理」。
    """
    d = load()
    if not d:
        return 2
    try:
        sys.stdin.reconfigure(encoding="utf-8-sig", errors="replace")
    except Exception:
        pass
    n, missing = 0, []
    for line in sys.stdin:
        line = line.rstrip("\r\n").lstrip("\ufeff")
        if not line.strip():
            continue
        rel, _, note = line.partition("\t")
        rel = rel.strip().replace("\\", "/")
        if rel in d["files"]:
            d["files"][rel]["done"] = True
            d["files"][rel]["ts"] = datetime.now().isoformat(timespec="seconds")
            if note.strip():
                d["files"][rel]["note"] = note.strip()
            n += 1
        else:
            missing.append(rel)
    save(d)
    print(f"已标记 {n} 个")
    if missing:
        print(f"有 {len(missing)} 条不在账本里（未标记）：", file=sys.stderr)
        for rel in missing:
            print("   ", rel, file=sys.stderr)
        return 1
    return 0


def cmd_verify(args):
    d = load()
    if not d:
        return 2
    from collections import Counter
    tot, done = Counter(), Counter()
    for v in d["files"].values():
        tot[v["level"]] += 1
        if v["done"]:
            done[v["level"]] += 1
    l1 = done.get(1, 0) / tot.get(1, 1) * 100
    l2 = done.get(2, 0) / tot.get(2, 1) * 100
    ok = l1 >= 100 and l2 >= 90
    print(f"L1 {l1:.0f}%（要求 100）  L2 {l2:.0f}%（要求 90）")
    if ok:
        print("VERIFY: PASS —— 达到「读进来」的门槛")
        print("下一步：随机抽 3 个 mark 过的文件，用自己的话复述要点，复述不出就是作假。")
        return 0
    miss1 = [r for r, v in d["files"].items() if v["level"] == 1 and not v["done"]]
    if miss1:
        print(f"VERIFY: FAIL —— L1 还差 {len(miss1)} 个")
        for r in miss1[:10]:
            print("   ", r)
    else:
        # 2026-12-15：L1 齐但 L2 不到 90% 时，旧版只印「L1 还差 0 个」一误导
        need = -(-int(tot.get(2, 0) * 90) // 100)
        print(f"VERIFY: FAIL —— L1 已齐；L2 还差 {max(0, need - done.get(2, 0))} 篇"
              f"（当前 {done.get(2, 0)}/{tot.get(2, 0)}，要到 {need}）")
    print("（提示：verify 不重扫磁盘；库文件有增删先跑 rescan 再 verify）")
    return 1


def main():
    ap = argparse.ArgumentParser(description="读库进度账本")
    sub = ap.add_subparsers(dest="cmd")

    sub.add_parser("init")
    sub.add_parser("rescan")
    sub.add_parser("stat")
    p = sub.add_parser("next"); p.add_argument("-n", type=int, default=20); p.add_argument("--level", type=int)
    p = sub.add_parser("mark"); p.add_argument("path"); p.add_argument("--note", default="")
    sub.add_parser("mark-batch")
    sub.add_parser("verify")

    args = ap.parse_args()
    fn = {"init": cmd_init, "rescan": cmd_rescan, "stat": cmd_stat, "next": cmd_next,
          "mark": cmd_mark, "mark-batch": cmd_mark_batch, "verify": cmd_verify}.get(args.cmd)
    if not fn:
        ap.print_help()
        return 2
    return fn(args)


if __name__ == "__main__":
    sys.exit(main())
