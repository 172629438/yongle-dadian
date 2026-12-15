#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
refrank.py · 被引排行

**本库原创。** 不来自任何来源仓。

要解决的问题（2026-12-13 自省得出）：
「分档精读」这个做法有个漏洞——如果某篇「结构平平但密度极高」（如
`40-methods/执行闭环与四盲区.md`：只有六节，109 行里却藏着「超预算 2 倍就停」
与子代理分派七尺度），只读标题就会漏掉它。

**客观判据**：一篇被其他文件引用得越多，说明它越是被当作权威。按被引次数排序，
优先全文读前几名——这比按「标题看起来重不重要」排要可靠。

用法：
  python tools/refrank.py                 # 全库排行
  python tools/refrank.py --top 10        # 只看前 10
  python tools/refrank.py --json          # 机器可读
  python tools/refrank.py --detail <文件名>  # 看某篇被谁引用（用于判断它为什么重要）
"""
import io
import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "__pycache__", "node_modules", "技能库", "_variants"}  # 2026-12-15：跳技能库（994 SKILL.md 同名叫 SKILL，会把排行榜刷满）

# 只算「读者会去查」的层；生成物与台账不算（它们不被当权威引用）
COUNT_LAYERS = ("00-START.md", "README.md", "INDEX.md", "QUICKSTART.md",
                "01-core", "10-skills", "20-experience", "30-tools",
                "40-methods", "50-cases", "60-patterns", "70-external", "90-meta")

# 不把下列文件当「引用源」：它们要么是生成物（会大量列出文件名），要么是台账/记录
# （自然会把全库名字拖一遍）。 2026-12-13 实测：`工具与运行时` 被引 198 次，
# 其中 142 次来自 `cut-index.md`（生成物）、34 次来自 `动作索引.md`（生成物）——
# **不去掉它们，排行榜把人指正相反的方向：被生成物引得多 ≠ 被当权威。**
EXCLUDE_AS_SOURCE = {
    "90-meta/cut-index.md",
    "90-meta/provenance-map.tsv",
    "90-meta/sanitization-report.md",
    "90-meta/intake-log.md",
    "90-meta/验证记录.md",
    "90-meta/精读记录-20261213.md",
    "20-experience/动作索引.md",
    "50-cases/案例-资产库可执行性改造.md",
}


def iter_md():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            yield rel, p


def main():
    as_json = "--json" in sys.argv
    top = 0
    if "--top" in sys.argv:
        try:
            top = int(sys.argv[sys.argv.index("--top") + 1])
        except (IndexError, ValueError):
            top = 0
    detail = None
    if "--detail" in sys.argv:
        try:
            detail = sys.argv[sys.argv.index("--detail") + 1]
        except IndexError:
            detail = None

    files = list(iter_md())
    # 每篇的「简称」= 去掉 .md 的文件名，用来匹配裸引用
    names = {rel: os.path.splitext(os.path.basename(rel))[0] for rel, _ in files}
    # 名字越短越容易误配（如「README」「陷阱」），过滤掉极短名与通用名
    GENERIC = {"README", "INDEX", "QUICKSTART", "CONTRIBUTING", "LICENSE", "动作索引"}
    countable = {rel: n for rel, n in names.items()
                 if n not in GENERIC and len(n) >= 4
                 and any(rel.startswith(L) for L in COUNT_LAYERS)}

    counts = defaultdict(int)
    by = defaultdict(list)   # 被引篇 → [(引用者, 次数)]

    for rel, p in files:
        if rel.replace("\\", "/") in EXCLUDE_AS_SOURCE:
            continue
        try:
            text = io.open(p, encoding="utf-8").read()
        except Exception:
            continue
        for target, name in countable.items():
            if target == rel:
                continue
            # 匹配带 .md 的完整名，或裸名（后面不跟 .md，避免重复计）
            n_full = len(re.findall(re.escape(name) + r"\.md", text))
            n_bare = len(re.findall(re.escape(name) + r"(?!\.md)", text))
            hit = n_full + n_bare
            if hit > 0:
                counts[target] += hit
                by[target].append((rel, hit))

    ranked = sorted(counts.items(), key=lambda x: -x[1])
    if top:
        ranked = ranked[:top]

    if detail:
        matches = [r for r in counts if detail in r]
        if not matches:
            print(f"没找到包含「{detail}」的文件")
            return 1
        for m in matches:
            print(f"== {m}  被引 {counts[m]} 次 ==")
            for src, n in sorted(by[m], key=lambda x: -x[1]):
                print(f"   {n:>3}  {src}")
        return 0

    if as_json:
        print(json.dumps([{"file": f, "refs": n} for f, n in ranked],
                         ensure_ascii=False, indent=2))
        return 0

    print(f"全库 {len(files)} 篇 md，被引排行（只算可被当权威引用的层）：")
    for i, (f, n) in enumerate(ranked, 1):
        print(f"{i:>3}. {n:>4} 次  {f}")
    print()
    print("判据：被引越多 = 越被当作权威 → 优先全文读这几篇，别只读标题结构。")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
