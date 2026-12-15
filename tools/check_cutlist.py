# -*- coding: utf-8 -*-
"""check_cutlist.py — 校验「剔除清单」的覆盖完整性

**本库原创。** 不来自任何来源仓。

2026-12-13 复核指出：剔除表用「范围合并」写法，读者无法确认
范围里到底剔了哪几条，也无法核对总数与「剔除 N 条」是否一致。

本脚本做三件事：
  1. 解析每份文件的剔除表，支持 `E06-0061 ～ 0067`、`E06-0033 / 0035 / 0070`
     （后者第一项带前缀、后续只写数字）两种写法；
  2. 统计「正文收录」（以 `- **E..` 开头的行）与「剔除表」的编号集合；
  3. 列出「原文里有、但既没收也没在剔除表里」的编号——这些是真正的漏账。

只读，不改任何文件。

**基线前提（2026-12-16 补，应审查 F6）**：本检查只在「HANA_SRC 指向**收录当时**的源快照」时有效。
源库会漂移（编号改系、条目重写）——当源与库的编号重合率 < 50% 时，它报的是
「基线不匹配」，退出码 2，而不是「未归类」；此时别把数当漏账。

用法：
  HANA_SRC=<收录当时的源目录> python tools/check_cutlist.py
（不设 HANA_SRC → 退出码 2：实时的经验库会漂移，不能当基线）
"""
import os
import re
import sys

VAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "20-experience")
SRC = os.environ.get("HANA_SRC", "")  # 必填：收录当时的源快照（默认不再隐式指向实时经验库）

PAIRS = [
    ("输出质量与验证.md", "输出质量与验证.md"),
    ("代码审查.md", "代码审查.md"),
    ("工具与运行时.md", "工具与运行时.md"),
    ("语言与框架陷阱.md", "语言与框架陷阱.md"),
    ("模型协作.md", "模型协作.md"),
    ("工作流与协作.md", "工作流与协作.md"),
    ("记忆与定时任务治理.md", "记忆与定时任务治理.md"),
    ("安全与逆向.md", "安全与逆向.md"),
    ("数据与系统工程.md", "数据与系统工程.md"),
    ("前端与设计.md", "前端与设计.md"),
    ("文档与演示文稿.md", "文档与演示文稿.md"),
]

FULL = re.compile(r"^([A-Z]\d+)-(\d+)$")
BARE = re.compile(r"^(\d+)$")


def expand(cell):
    """展开一格里的编号写法；纯数字沿用本格内上一个完整前缀"""
    out = set()
    last_prefix = None
    # 分隔符：中文顿号、逗号、斜杠、全角斜杠 都要认
    tokens = re.split(r"[/／、，,]", cell)
    for tok in tokens:
        tok = tok.strip()
        if not tok:
            continue
        # 范围：A ～ B
        m = re.match(r"^(.*?)\s*[～~]\s*(.*)$", tok)
        if m:
            a, b = m.group(1).strip(), m.group(2).strip()
            fa = FULL.match(a)
            if fa:
                last_prefix = fa.group(1)
                lo = int(fa.group(2))
            else:
                fb = BARE.match(a)
                if fb and last_prefix:
                    lo = int(fb.group(1))
                else:
                    continue
            fb2 = FULL.match(b)
            if fb2:
                hi = int(fb2.group(2))
            else:
                f2 = BARE.match(b)
                if not f2:
                    continue
                hi = int(f2.group(1))
            if last_prefix and hi >= lo and hi - lo < 500:
                for i in range(lo, hi + 1):
                    out.add("%s-%04d" % (last_prefix, i))
            continue
        f = FULL.match(tok)
        if f:
            last_prefix = f.group(1)
            out.add("%s-%s" % (f.group(1), f.group(2)))
            continue
        b2 = BARE.match(tok)
        if b2 and last_prefix:
            out.add("%s-%04d" % (last_prefix, int(b2.group(1))))
    return out


def src_ids(path):
    s = set()
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"^\[([A-Z]\d+-\d+)\]", line.strip())
        if m:
            s.add(m.group(1))
    return s


def kept_ids(txt):
    """正文收录：`- **E..**` 开头条目的所有编号（一行可能挂多个，如
    `- **E34-0018 / E34-0055**`，全部算已收）"""
    s = set()
    for line in txt.splitlines():
        st = line.strip()
        if not st.startswith("- **"):
            continue
        s |= set(re.findall(r"([A-Z]\d+-\d+)", st))
    return s


def main():
    if not SRC:
        print("需要 HANA_SRC 指向【收录当时的源快照】（实时经验库会漂移，不能当基线）——不跑，避免假红/假绿。")
        return 2
    if not os.path.isdir(SRC):
        print(f"源目录不存在：{SRC} —— 不跑，避免假绿。")
        return 2
    total_gap = 0
    drift = []
    for vname, sname in PAIRS:
        vp = os.path.join(VAULT, vname)
        sp = os.path.join(SRC, sname)
        if not (os.path.isfile(vp) and os.path.isfile(sp)):
            continue
        txt = open(vp, encoding="utf-8").read()
        kept = kept_ids(txt)
        idx = txt.find("剔除清单")
        cut = set()
        if idx >= 0:
            for line in txt[idx:].splitlines():
                st = line.strip()
                if not st.startswith("|"):
                    continue
                cells = [c.strip() for c in st.strip("|").split("|")]
                if len(cells) < 2 or set(cells[0]) <= set("-: "):
                    continue
                cut |= expand(cells[0])
        src = src_ids(sp)
        univ = kept | cut
        ratio = (len(src & univ) / len(src)) if src else 1.0
        if src and ratio < 0.5:
            drift.append((vname, len(src), len(src & univ)))
            print("%-20s 源=%3d 收=%3d 剔表=%3d 基线不匹配（重合 %d/%d）——需收录当时的 HANA_SRC 快照" %
                  (vname.replace(".md", ""), len(src), len(kept), len(cut), len(src & univ), len(src)))
            continue
        missing = src - kept - cut
        overlap = kept & cut
        note = ""
        if missing:
            note += " 未归类 %d" % len(missing)
            total_gap += len(missing)
        if overlap:
            note += " 收剔重叠 %d" % len(overlap)
        print("%-20s 源=%3d 收=%3d 剔表=%3d %s%s"
              % (vname.replace(".md", ""), len(src), len(kept), len(cut),
                 "✓" if not missing and not overlap else "✗", note))
        if missing and len(missing) <= 999:
            print("      未归类：%s" % ", ".join(sorted(missing)))

    print("\n合计未归类：%d 条" % total_gap)
    if drift:
        print("基线不匹配 %d 份——源目录已漂移，不能用它判漏账；设 HANA_SRC 指向收录当时快照再跑" % len(drift))
        return 2
    return 0 if total_gap == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
