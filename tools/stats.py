#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
stats.py · 永乐大典库体测量器

**本库原创。** 不来自任何来源仓。

用途：给出这个库的客观数字，供 README / INDEX / 诊断报告引用。
原则：所有数字现算，不抄任何文件头里的手写统计（历史上手写数字已漂移三次）。

输出分四块：
  1. 规模：文件数 / md 数 / 字节数 / 分层份数
  2. 条目：经验条目数 / 方法条目数（按编号模式识别）
  3. 可执行性：条目里带「判据/验证/命令/断言/实测数字」的比例（弱模型可执行率）
  4. 缺陷：死引用 / 空条目 / 数字与磁盘不符的文档

用法：
  python tools/stats.py            # 人类可读
  python tools/stats.py --json     # 机器可读
  python tools/stats.py --jobs     # 只报缺陷，供 CI 用（有缺陷退出码 1）
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 编号模式：经验条目 E06-0026 / C3-0040 / C11-0049 / M01 / R151 / A1 等
# 2026-12-13 修：原正则漏了全量补录的 `C数字-四位` 格式，导致统计与索引同步漏计一半以上条目
ENTRY_RE = re.compile(
    r"^\s*(?:[-*]\s+)?\*\*\s*([EC]\d{1,2}-\d{4}|[MRAI]\d{1,3}(?:/[A-Z]\d+)*)\s*\*\*"
    r"|^\s*(?:[-*]\s+)?\*\*([EC]\d{1,2}-\d{4})\b"
)
# 判据性语言：出现任一即认为该条目带可执行信息
JUDGE_WORDS = ("判据", "验证", "复算", "断言", "实测", "退出码", "命令", "必须", ">", "==")
# 空话标记：只有这些词而无具体动词/数字，判为软条目
SOFT_WORDS = ("注意", "重视", "要有", "尽量", "适当", "合理", "综合考虑", "灵活")
HARD_WORDS = ("grep", "python", "assert", "== 0", "==", "行", "字节", "sha", "exit", "输出")

LINK_RE = re.compile(r"`([^`]+?\.(?:md|py|json|yaml|txt))`")

# 本库的层——指向这些前缀的引用是真「指路」，死了就是缺陷
OWN_LAYERS = ("01-core/", "10-skills/", "20-experience/", "30-tools/",
              "40-methods/", "50-cases/", "60-patterns/", "70-external/",
              "90-meta/", "tools/", "_inbox/")

def classify_ref(ref: str) -> str:
    """给一条引用分类。口径是现场测出来的，不是拍的：
      own   = 指向本库某层（读者会照着去查）→ 死了算缺陷
      env   = 符号化环境路径（%XXX%/）或宿主配置 → 本库不解析，不算缺陷
      src   = 源仓出处路径（10-rules/ 97-docs/ agents/ docs/ 等）→ 出处行，合法
      bare  = 只写文件名 → 全库同名文件命中即可
    """
    if "%" in ref or ref.startswith("~") or ref.startswith("C:"):
        return "env"
    head = ref.replace("\\", "/").split("/")[0] + ("/" if "/" in ref.replace("\\", "/") else "")
    if head in OWN_LAYERS or ref.replace("\\", "/").startswith(OWN_LAYERS):
        return "own"
    if "/" in ref.replace("\\", "/"):
        return "src"
    return "bare"


def walk_md():
    for p in sorted(ROOT.rglob("*.md")):
        if ".git" in p.parts or "__pycache__" in p.parts:
            continue
        yield p


def layer_of(p: Path) -> str:
    rel = p.relative_to(ROOT)
    return rel.parts[0] if len(rel.parts) > 1 else "(根)"


def count_entries(text: str):
    """返回 (条目数, 硬条目数, 软条目数)"""
    lines = text.splitlines()
    total = hard = soft = 0
    # 条目 = 以编号开头的行 + 其后到下一个条目/标题之前的所有行
    starts = [i for i, ln in enumerate(lines) if ENTRY_RE.search(ln)]
    for idx, s in enumerate(starts):
        e = starts[idx + 1] if idx + 1 < len(starts) else len(lines)
        block = "\n".join(lines[s:e])
        total += 1
        has_judge = any(w in block for w in JUDGE_WORDS)
        has_hard = any(w in block for w in HARD_WORDS)
        has_num = bool(re.search(r"\d", block))
        if has_judge and (has_hard or has_num):
            hard += 1
        elif any(w in block for w in SOFT_WORDS) and not has_judge:
            soft += 1
    return total, hard, soft


def _name_index():
    """全库文件名集合（只建一次）。

    2026-12-16（应 J-12/R-12）：原来每条引用都 ROOT.rglob(name) 一次，
    20,877 条引用 × 19,312 文件 → 全量跑 50–60 分钟。改成一次性建 set，O(refs+files)。
    """
    global _NAME_INDEX
    if _NAME_INDEX is None:
        s = set()
        for fp in ROOT.rglob("*"):
            if ".git" in fp.parts or "__pycache__" in fp.parts:
                continue
            if fp.is_file():
                s.add(fp.name)
        _NAME_INDEX = s
    return _NAME_INDEX


_NAME_INDEX = None


def check_links(md_files):
    """返回 (死引用分类表, 各类计数)。只把 own 类算缺陷。

    关键区分（2026-12-13 实测得出）：收录物（带 `<!-- 来源仓：... -->` 头）的正文是原文照录，
    里面的 `tools/xxx.py` 写的是**源仓**的脚本，不是本库的。对这类文件，own 层路径死了降级为 src，
    不算缺陷。反过来，本库原创文件（无来源头）里指向 own 层的路径死了，就是断链。

    2026-12-15 追加：技能库（`10-skills/技能库/`）是原样搬运，SKILL.md 没有来源头；
    它正文里的 `tools/...` 是源仓脚本。对技能库（本库生成的 DEPENDENCIES.md 除外）
    里以 `tools/` 开头的引用降级为 src——与 deadref_check.py / link_check.py 早把技能库
    排除在库内引用之外同口径（提案：90-meta/提案-20261215-stats技能库豁免.md）。
    """
    dead = {"own": [], "src": [], "bare": []}
    n = {"own": 0, "env": 0, "src": 0, "bare": 0}
    for p in md_files:
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = p.read_text(encoding="utf-8", errors="replace")
        head = text[:1200]
        # 2026-12-15：旧写法 `("来源仓" in head) or ("原路径" in head)` 会把
        # 「不来自任何来源仓」这类原创句也当收录物（AUTONOMY 等 20 份）→ 改成只认行首的收录头。
        is_intake = bool(re.search(r"(?m)^\s*(?:<!--\s*)?(来源仓|原路径)\s*[:：]", head))
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        # 与 deadref_check.py 同口径：四仓精读报告里提到的是「源仓有什么」，不是「本库有什么」
        if rel.startswith("90-meta/repo-inventory/"):
            is_intake = True
        # 2026-12-15：技能库原样搬运（无来源头），正文里的 tools/ 是源仓脚本路径。
        # 只放 tools/ 前缀，并排除本库生成的 DEPENDENCIES.md（它引的 tools/ 是本库的）。
        skill_intake = (rel.startswith("10-skills/技能库/")
                        and not rel.endswith("/DEPENDENCIES.md"))
        for m in LINK_RE.finditer(text):
            ref = m.group(1).strip()
            if ref.startswith("http") or " " in ref or "<" in ref or "*" in ref:
                continue
            kind = classify_ref(ref)
            if kind == "own" and is_intake:
                kind = "src"          # 收录物里的 own 层路径 = 源仓路径
            elif (kind == "own" and skill_intake
                  and ref.replace("\\", "/").startswith("tools/")):
                kind = "src"          # 技能库里的源仓 tools 路径
            n[kind] = n.get(kind, 0) + 1
            if (ROOT / ref.replace("\\", "/")).exists():
                continue
            # 允许只写文件名：全库搜同名文件（用一次性文件名集合，不逐条 rglob）
            if Path(ref.replace("\\", "/")).name in _name_index():
                continue
            if kind in dead:
                dead[kind].append((str(p.relative_to(ROOT)), ref))
    return dead, n


def main():
    as_json = "--json" in sys.argv
    jobs_only = "--jobs" in sys.argv

    md_files = list(walk_md())
    all_files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts
                 and "__pycache__" not in p.parts]
    total_bytes = sum(p.stat().st_size for p in all_files)

    layers = {}
    for p in md_files:
        layers.setdefault(layer_of(p), []).append(p)

    entries_total = entries_hard = entries_soft = 0
    per_layer = {}
    for p in md_files:
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = p.read_text(encoding="utf-8", errors="replace")
        t, h, s = count_entries(text)
        entries_total += t
        entries_hard += h
        entries_soft += s
        lay = layer_of(p)
        d = per_layer.setdefault(lay, {"md": 0, "entries": 0, "hard": 0, "soft": 0})
        d["md"] += 1
        d["entries"] += t
        d["hard"] += h
        d["soft"] += s

    dead, n_refs = check_links(md_files)
    dead_own = dead["own"]

    result = {
        "files": len(all_files),
        "md": len(md_files),
        "bytes": total_bytes,
        "kb": round(total_bytes / 1024, 1),
        "layers": {k: len(v) for k, v in sorted(layers.items())},
        "per_layer": per_layer,
        "entries": {
            "total": entries_total,
            "hard": entries_hard,
            "soft": entries_soft,
            "hard_ratio": round(entries_hard / entries_total, 3) if entries_total else 0,
            "soft_ratio": round(entries_soft / entries_total, 3) if entries_total else 0,
        },
        "links": {"checked": sum(n_refs.values()), "kinds": n_refs,
                  "dead_own": len(dead["own"]), "dead_bare": len(dead["bare"]),
                  "dead_src": len(dead["src"]), "dead_list": dead_own[:40]},
        "tools_py": len(list((ROOT / "tools").glob("*.py"))) if (ROOT / "tools").exists() else 0,
    }

    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif jobs_only:
        if dead_own:
            print(f"DEAD OWN-LAYER LINKS: {len(dead_own)}")
            for f, r in dead_own:
                print(f"  {f} -> {r}")
            sys.exit(1)
        print("OK: no dead own-layer links")
    else:
        print(f"文件 {result['files']} · md {result['md']} · {result['kb']} KB · tools 脚本 {result['tools_py']} 个")
        print("分层：", " / ".join(f"{k} {v}" for k, v in result["layers"].items()))
        e = result["entries"]
        print(f"编号条目 {e['total']} 条：硬（带判据/命令/数字）{e['hard']} = {e['hard_ratio']:.1%}"
              f" · 软（只有形容词）{e['soft']} = {e['soft_ratio']:.1%}")
        for k, d in sorted(per_layer.items()):
            if d["entries"]:
                r = d["hard"] / d["entries"] if d["entries"] else 0
                print(f"  {k:<16} 条目 {d['entries']:>4} · 硬 {d['hard']:>4} ({r:.0%}) · 软 {d['soft']}")
        print(f"引用 {result['links']['checked']} 处（"
              + " / ".join(f"{k} {v}" for k, v in n_refs.items()) + "）")
        print(f"  死引用：指向本库层 {len(dead['own'])} 处（**缺陷**）· 裸文件名 {len(dead['bare'])} · 源仓出处 {len(dead['src'])}（合法）")
        for f, r in dead_own:
            print(f"  DEAD-OWN {f} -> {r}")
    if dead_own and not as_json and not jobs_only:
        sys.exit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
