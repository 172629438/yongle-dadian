# -*- coding: utf-8 -*-
"""learn_deck.py — 一份新 deck 的学习流水线（把原来手跑的 4 步串起来）。

原流程（手工）：
  1. render 每页 PNG
  2. 拼版降规模（看图用）
  3. dissect --no-render
  4. library.py ingest 入库
  → 再人工写 charter.md + intent-cards.md

本脚本把 1–4 自动化，最后打印"还需人工写什么"。

用法：
    python learn_deck.py "<deck.pptx>" --slug "隆基-XXX-YYYY" [--out <dir>] [--no-montage]

产出（默认 out = %HANAKO%\\workspaces\\deck-learning\\work\\<slug>）：
    pages/     逐页 PNG
    montage/   拼版大图（2x2）
    profile.json + reading.md   （机器实测层）
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HANAKO = HERE.parents[2]          # skills/deck-apprentice/scripts -> .hanako
DEFAULT_ROOT = HANAKO / "workspaces" / "deck-learning" / "work"


def run(desc: str, args: list[str]) -> int:
    print(f"\n=== {desc} ===")
    print("  $", " ".join(args))
    r = subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=1800)
    tail = (r.stdout or "")[-1500:]
    if tail:
        print(tail)
    if r.returncode != 0:
        print("  !! rc", r.returncode, (r.stderr or "")[-600:])
    return r.returncode


def main() -> int:
    ap = argparse.ArgumentParser(description="新 deck 学习流水线")
    ap.add_argument("pptx")
    ap.add_argument("--slug", required=True, help="入库名（如 隆基-XXX-0914）")
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-montage", action="store_true")
    ns = ap.parse_args()

    pptx = str(Path(ns.pptx).resolve())
    out = Path(ns.out).resolve() if ns.out else (DEFAULT_ROOT / ns.slug)
    out.mkdir(parents=True, exist_ok=True)

    py = sys.executable
    rc = 0

    # 1. 拆解（dissect **自带渲染** → 同时产出 pages/ 与视觉层 L2）
    #    注意：必须让它渲染。--no-render 会让 L2 视觉层永久缺失（margins/density=None）。
    rc |= run("1/3 拆解（dissect，含渲染）",
              [py, str(HERE / "dissect.py"), pptx, "--out", str(out), "--dpi", "150"])

    # 2. 拼版（对 dissect 产出的 pages/）
    if not ns.no_montage:
        rc |= run("2/3 拼版降规模", [py, str(HERE / "montage.py"), str(out / "pages"),
                                     "--out", str(out / "montage"), "--cols", "2", "--rows", "2", "--cell", "1100"])

    # 3. 入库
    prof = out / "profile.json"
    if prof.exists():
        rc |= run("3/3 入库（library ingest）", [py, str(HERE / "library.py"), "ingest", str(prof), "--name", ns.slug])
    else:
        print("\n!! 未生成 profile.json，跳过入库")
        rc |= 1

    print("\n" + "=" * 60)
    print("机器层完成。**还需人工写两件**（这才是这份 deck 的价值）：")
    print(f"  1. charter.md      → {out / 'charter.md'}  （设计宪法，只写多页复现的规则）")
    print(f"  2. intent-cards.md → {out / 'intent-cards.md'} （逐页意图卡，判断为主）")
    print("  看图：先读 reading.md，再看 montage/*.png，两者都要看。")
    print("=" * 60)
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
