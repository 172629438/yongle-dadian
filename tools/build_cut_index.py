# -*- coding: utf-8 -*-
"""build_cut_index.py — 生成「逐条剔除索引」

**本库原创。** 不来自任何来源仓。

2026-12-13 复核指出：剔除表用「范围合并」写法时，同一行几十条共用一句理由，
读者无法确认某一条到底为什么被剔。

不改那张表（重复写 500 条理由无收益），而是另生成一份索引：
**每个被剔编号一行**，注明它落在哪份文件的哪一行、该行的理由是什么。
这样任何一条都能一步查到归因，而理由仍按类复用。

只读源文件，写 90-meta/cut-index.md。

用法：python tools/build_cut_index.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.path.join(ROOT, "20-experience")
OUT = os.path.join(ROOT, "90-meta", "cut-index.md")

FILES = [
    "输出质量与验证", "代码审查", "工具与运行时", "语言与框架陷阱",
    "模型协作", "工作流与协作", "记忆与定时任务治理", "安全与逆向",
    "数据与系统工程", "前端与设计", "文档与演示文稿",
]

FULL = re.compile(r"^([A-Z]\d+)-(\d+)$")
BARE = re.compile(r"^(\d+)$")


def expand(cell):
    out, last_prefix = [], None
    for tok in re.split(r"[/／、，,]", cell):
        tok = tok.strip()
        if not tok:
            continue
        m = re.match(r"^(.*?)\s*[～~]\s*(.*)$", tok)
        if m:
            a, b = m.group(1).strip(), m.group(2).strip()
            fa = FULL.match(a)
            if fa:
                last_prefix, lo = fa.group(1), int(fa.group(2))
            else:
                fb = BARE.match(a)
                if not (fb and last_prefix):
                    continue
                lo = int(fb.group(1))
            fb2 = FULL.match(b)
            hi = int(fb2.group(2)) if fb2 else (int(BARE.match(b).group(1)) if BARE.match(b) else None)
            if hi is not None and last_prefix and 0 <= hi - lo < 500:
                out += ["%s-%04d" % (last_prefix, i) for i in range(lo, hi + 1)]
            continue
        f = FULL.match(tok)
        if f:
            last_prefix = f.group(1)
            out.append("%s-%s" % (f.group(1), f.group(2)))
            continue
        b2 = BARE.match(tok)
        if b2 and last_prefix:
            out.append("%s-%04d" % (last_prefix, int(b2.group(1))))
    return out


def main():
    rows = []
    for name in FILES:
        p = os.path.join(VAULT, name + ".md")
        if not os.path.isfile(p):
            continue
        lines = open(p, encoding="utf-8").read().splitlines()
        start = next((i for i, l in enumerate(lines) if l.strip().startswith("## 剔除清单")), None)
        if start is None:
            continue
        for i in range(start, len(lines)):
            st = lines[i].strip()
            if st.startswith("## ") and i > start:
                break
            if not st.startswith("|"):
                continue
            cells = [c.strip() for c in st.strip("|").split("|")]
            if len(cells) < 2 or set(cells[0]) <= set("-: "):
                continue
            reason = cells[1]
            for cid in expand(cells[0]):
                rows.append((cid, name, i + 1, reason))

    rows.sort(key=lambda r: (r[0].split("-")[0], r[0]))
    seen = {}
    for cid, name, ln, reason in rows:
        seen.setdefault(cid, (name, ln, reason))

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("# 逐条剔除索引 · cut-index\n\n")
        f.write("> **本库原创。** 不来自任何来源仓；由 `tools/build_cut_index.py` 自动生成，勿手改。\n")
        f.write("> 每个被剔除的经验编号一行：它原来在源库存在、但没被收进本库，\n")
        f.write("> 理由见对应文件的那一行。这样任何一条都能一步查到归因，\n")
        f.write("> 而理由仍按类复用，不必为 500+ 条各写一句。\n\n")
        f.write("| 编号 | 所属域 | 理由所在行 |\n|---|---|---|\n")
        for cid in sorted(seen, key=lambda c: (c.split("-")[0], c)):
            name, ln, reason = seen[cid]
            brief = reason if len(reason) <= 40 else reason[:38] + "…"
            f.write("| `%s` | %s | L%d · %s |\n" % (cid, name, ln, brief))
        f.write("\n## 数字\n\n共 **%d** 条剔除记录（去重后 %d 条）。\n"
                % (len(rows), len(seen)))

    print("写出 %s" % OUT)
    print("剔除记录 %d 条（去重 %d）" % (len(rows), len(seen)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
