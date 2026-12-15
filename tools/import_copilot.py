# -*- coding: utf-8 -*-
"""把 awesome-copilot 的技能并入技能库。

来源：本文件为原创 · 2026-12-14。

规则（与 bulk_skills.py 一致）：
  - 名字未被占用 → 技能库/<name>/
  - 名字已存在 → _variants/<name>@awesome-copilot/（不覆盖主份）
  - 更新 _manifest.json（追加来源标记，不改已有条目）

用法：
  python tools/import_copilot.py <解压后的 skills 目录> [--dry]
"""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "10-skills", "技能库")
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}
SOURCE_TAG = "awesome-copilot"


def copy_tree(src, dst):
    n = 0
    if os.path.exists(dst):
        shutil.rmtree(dst)
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        rel = os.path.relpath(dirpath, src)
        tgt = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(tgt, exist_ok=True)
        for fn in filenames:
            try:
                shutil.copy2(os.path.join(dirpath, fn), os.path.join(tgt, fn))
                n += 1
            except OSError as e:
                print(f"[warn] {fn}: {e}")
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", help="awesome-copilot 的 skills 目录")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    if not os.path.isdir(a.src):
        print(f"源不存在: {a.src}")
        return 2

    have = {d for d in os.listdir(LIB) if os.path.isdir(os.path.join(LIB, d)) and d != "_variants"}
    cand = sorted(d for d in os.listdir(a.src) if os.path.isdir(os.path.join(a.src, d)))
    new = [c for c in cand if c not in have]
    dup = [c for c in cand if c in have]

    print(f"候选 {len(cand)}  新增 {len(new)}  重名进变体 {len(dup)}")
    if a.dry:
        return 0

    vdir = os.path.join(LIB, "_variants")
    os.makedirs(vdir, exist_ok=True)
    copied = 0
    for c in new:
        copied += copy_tree(os.path.join(a.src, c), os.path.join(LIB, c))
    for c in dup:
        copied += copy_tree(os.path.join(a.src, c), os.path.join(vdir, f"{c}@{SOURCE_TAG}"))

    # 更新 manifest：追加新条目，不改已有
    mp = os.path.join(LIB, "_manifest.json")
    man = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {"entries": []}
    existing = {e["name"] for e in man["entries"]}
    added = 0
    for c in new:
        if c in existing:
            continue
        d = os.path.join(LIB, c)
        files = sum(len(fs) for _, _, fs in os.walk(d))
        size = sum(os.path.getsize(os.path.join(b, f)) for b, _, fs in os.walk(d) for f in fs)
        man["entries"].append({
            "name": c, "source": SOURCE_TAG, "files": files, "bytes": size,
            "skill_md_sha256": "", "also_at": [],
            "variants": [],   # 2026-12-15：new 与 dup 互斥，原条件恒假；dup 的在下面循环统一加
        })
        added += 1
    for c in dup:
        for e in man["entries"]:
            if e["name"] == c and SOURCE_TAG not in e.get("variants", []):
                e.setdefault("variants", []).append(SOURCE_TAG)
    man["entries"].sort(key=lambda e: e["name"])
    man["summary"] = man.get("summary", {})
    man["summary"]["mains"] = len([e for e in man["entries"]])
    man["summary"]["variants"] = sum(len(e.get("variants", [])) for e in man["entries"])

    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(man, f, ensure_ascii=False, indent=1)

    print(f"复制 {copied} 文件；manifest 追加 {added} 条，现有 {len(man['entries'])} 个主份")
    return 0


if __name__ == "__main__":
    sys.exit(main())
