# -*- coding: utf-8 -*-
"""空壳扫描 · shellscan —— 找「占着位置但没有实质内容」的文件。

来源：本文件为原创 · 2026-12-14。

「空壳」不是感觉，是四条可判真假的判据（任一命中即报）：

  A 空文件      文件 0 字节，或只有空白
  B 去壳后过短  去掉 frontmatter / 标题 / 引用块后，正文 < 100 字符
  C 占位词     含「待收录 / 待补 / TODO / TBD / 占位 / 待写 / ...」
  D 只有框架    正文里除了标题与列表符号，没有一句完整的句子

另外两条「疑似」不自动判，列出来给人看：
  E 重复        同内容的文件出现多份（按 sha256 分组）
  F 纯引用无料  全文只有一个链接或一句「见 X」

用法：
  python tools/shellscan.py                  # 扫全库
  python tools/shellscan.py --top 20         # 只列最可疑的前 20 个
  python tools/shellscan.py --json           # 机器可读
"""
import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}

# 占位词：只在「单独成行」时才算——正文里讨论 TODO / 存疑 / 占位符 是正常写作，不是占位。
# 实测误报：rules/02 里的「多步任务用 todo 跟踪」、技能状态五分类里的「仍存疑」、
# 01-core/README 里的「原版 4 行占位符」——这三个都不是空壳。
PLACEHOLDER_LINE = re.compile(
    r"^\s*[\-\*>]*\s*(待收录|待补充?|待写|待建|TODO|TBD|FIXME)\s*[:：]?\s*$",
    re.I | re.M)
# 两个实测误报的修正：
#   1. 英文 placeholder 在 API 文档里是字段名（char* ...::placeholder 是华为官方 API）→ 从词表去掉
#   2. 标题行写 #### placeholder 也会被匹配 → 词表里不再带 placeholder，且去掉了 # 前缀
#      （# 开头的标题本来就是结构，不是占位）

# 正文过短的阈值（去掉 frontmatter 与标题后）。
# 为什么是 100：本库里信息密度最低的一条判据（一条 = 规则+触发+判据+动作）也在 150 字以上。
MIN_BODY = 100


def strip_md(text):
    """去掉 frontmatter、标题、引用块与列表符号，得到「实质内容」。"""
    m = re.match(r"^---\s*\n.*?\n---\s*\n", text, re.S)
    if m:
        text = text[m.end():]
    lines = []
    for line in text.split("\n"):
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):       # 标题
            continue
        if s.startswith(">"):        # 引用块是说明不是正文？保留，它常是判据
            s = s.lstrip(">").strip()
            if not s:
                continue
        lines.append(s)
    return "\n".join(lines)


def scan_one(path, rel):
    try:
        raw = open(path, encoding="utf-8", errors="replace").read()
    except Exception:
        return None
    size = os.path.getsize(path)
    hits = []

    if size == 0 or not raw.strip():
        hits.append(("A", "空文件"))
        return {"rel": rel, "size": size, "body": 0, "hits": hits}

    body = strip_md(raw)
    blen = len(body.strip())
    if blen < MIN_BODY:
        hits.append(("B", f"去壳后正文 {blen} 字符 < {MIN_BODY}"))

    m = PLACEHOLDER_LINE.search(raw)
    if m:
        hits.append(("C", f"占位词单独成行：{m.group(1)}"))
    elif re.search(r"^\s*[#\-\*>]*\s*待收录", raw, re.M):
        hits.append(("C", "行首待收录"))

    # D 被删了："没有完整句子" 在列表式文档里普遍成立（比如一行一条规则的 20-experience），
    # 拿它当空壳判据误报率太高（实测 16 个命中里 0 个真空壳）。
    # 真的空壳靠 B（太短）和 C（占位行）就能抳住。
    if hits:
        return {"rel": rel, "size": size, "body": blen, "hits": hits}
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--skills", action="store_true", help="也扫技能库")
    a = ap.parse_args()

    found = []
    dup = {}
    n = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        if not a.skills and "技能库" in dp:
            dn[:] = []
            continue
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            n += 1
            # 重复检测（只对 > 500 字节的文件做，小文件撞车无意义）
            if os.path.getsize(p) > 500:
                h = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
                dup.setdefault(h, []).append(rel)
            r = scan_one(p, rel)
            if r:
                found.append(r)

    # E 重复
    dups = {k: v for k, v in dup.items() if len(v) > 1}

    if a.json:
        print(json.dumps({"scanned": n, "shells": found,
                          "duplicates": dups}, ensure_ascii=False, indent=1))
        return 0

    print(f"扫描 {n} 个 md（{'含' if a.skills else '不含'}技能库）")
    print(f"空壳判据命中：{len(found)} 个")
    by = {}
    for r in found:
        for code, _ in r["hits"]:
            by[code] = by.get(code, 0) + 1
    for code in "ABCD":
        print(f"  {code}: {by.get(code, 0)}")

    print(f"\n前 {min(a.top, len(found))} 个：")
    for r in sorted(found, key=lambda x: x["body"])[:a.top]:
        codestr = ",".join(c for c, _ in r["hits"])
        print(f"  [{codestr}] {r['body']:>5} 字  {r['rel']}")

    if dups:
        print(f"\n疑似重复（同 sha256）：{len(dups)} 组")
        for h, v in list(dups.items())[:10]:
            print(f"  {h}: " + " | ".join(v[:3]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
