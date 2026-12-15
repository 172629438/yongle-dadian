# -*- coding: utf-8 -*-
"""drop_backfill.py — 删除各域文件里的「全量补录」节

**本文件为原创。**

## 为什么需要
`import_source.py` 靠 `90-meta/provenance-map.tsv` 判断「哪些源条目已收录」。
一旦补录节写入库文件，这些补录条目就会被算成「已命中」，
下次 import 时不再导入——于是补录节里的旧版本（可能解析有缺陷）永远留在库里。

要重建整节，必须先把补录节删掉，让库回到「首版状态」，再重跑 provenance 与 import。

## 用法
    python tools/drop_backfill.py            # 预览
    python tools/drop_backfill.py --write
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.path.join(ROOT, "20-experience")

MARK = "\n## 全量补录（源库未收条目"


def main():
    write = "--write" in sys.argv
    total = 0
    for name in sorted(os.listdir(VAULT)):
        if not name.endswith(".md"):
            continue
        path = os.path.join(VAULT, name)
        txt = open(path, encoding="utf-8").read()
        cut = txt.find(MARK)
        if cut < 0:
            continue
        removed = txt[cut:]
        n = removed.count("\n- **")
        total += n
        print("%-24s 删除补录段 %d 行 / %d 条" % (name, removed.count("\n"), n))
        if write:
            open(path, "w", encoding="utf-8", newline="\n").write(txt[:cut].rstrip() + "\n")
    print("\n合计 %d 条  %s" % (total, "已删除" if write else "预览模式，加 --write"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
