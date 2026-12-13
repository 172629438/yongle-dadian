#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_all.py — 自证四件套的唯一入口，单一退出码

**本库原创。** 不来自任何来源仓。

存在理由（2026-12-13 复核指出）：
  四个脚本各自能跑，但没有「一次跑完」的入口，于是「只跑一部分」零成本。
  本脚本把四件套串起来，任一失败即整体返回 1。

用法：
  python tools/run_all.py           # 全跑
  python tools/run_all.py --quick   # 跳过 verify_remote 之外的慢项（当前无慢项，预留）

退出码：0 = 四件全绿；1 = 至少一件不通过
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CHECKS = [
    ("sanitize ", os.path.join("tools", "sanitize_check.py")),
    ("link     ", os.path.join("tools", "link_check.py")),
    ("deadref  ", os.path.join("tools", "deadref_check.py")),
    ("selfcheck", os.path.join("tools", "selfcheck.py")),
]


def main():
    print("run_all · %s" % ROOT)
    print("=" * 60)
    results = []
    for name, script in CHECKS:
        path = os.path.join(ROOT, script)
        if not os.path.isfile(path):
            print("[%s] MISSING   %s" % (name, script))
            results.append((name, 2))
            continue
        print("\n[%s] running %s ..." % (name, script))
        proc = subprocess.run([sys.executable, path], cwd=ROOT)
        results.append((name, proc.returncode))
        print("[%s] exit=%d" % (name, proc.returncode))

    print("\n" + "=" * 60)
    print("汇总：")
    bad = 0
    for name, code in results:
        mark = "OK  " if code == 0 else "FAIL"
        print("  %s %s  exit=%d" % (mark, name, code))
        if code != 0:
            bad += 1
    if bad:
        print("\n%d 件不通过 —— 不许提交（AUTONOMY.md 第三节）" % bad)
        return 1
    print("\n四件全绿，可以提交。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
