# -*- coding: utf-8 -*-
"""fix_guide.py — 统一各域文件开头的收录口径引导语

**本文件为原创。**

2026-12-13 全量补录后，各域文件开头的「只收 X，末尾列剔除理由」已与现实不符：
- 末尾的剔除表已换成指向 backfill-log 的一行
- 口径已从「只收跨环境可迁移」改为「全量收录、只剔失效」

用法：python tools/fix_guide.py [--write]
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.path.join(ROOT, "20-experience")

NEW = (
    "> 收录口径（2026-12-13 修正）：**全量收录、只剔失效**。本库读者是同机部署的新 agent，\n"
    "> 环境不变，具体命令与版本坑恰是最需要的东西；被剔的只剩「对象已失效」与「无判据的空条目」，\n"
    "> 逐条处置见 `90-meta/backfill-log.md`。"
)

# 命中这些特征的引导语行 → 替换
PAT = re.compile(r"^> .*(?:末尾列剔除理由|全部剔除|末尾列出剔除理由|末尾列剔除|只在文末列剔除).*$", re.M)


def main():
    write = "--write" in sys.argv
    for name in sorted(os.listdir(VAULT)):
        if not name.endswith(".md") or name == "README.md":
            continue
        path = os.path.join(VAULT, name)
        txt = open(path, encoding="utf-8").read()
        new, n = PAT.subn(NEW, txt)
        if n:
            print("%-24s 替换 %d 处" % (name, n))
            if write:
                open(path, "w", encoding="utf-8", newline="\n").write(new)
    print("\n%s" % ("已写入" if write else "预览模式，加 --write"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
