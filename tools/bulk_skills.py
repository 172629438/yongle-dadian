# -*- coding: utf-8 -*-
"""技能库搬运器 —— 把四个私有仓的全部 skills 收进本库。

来源：本文件为原创 · 2026-12-14。

去重规则（按 SKILL.md 的内容哈希，不是按名字）：
  - 同名同哈希 → 只留一份（优先级最高的源），manifest 记「别处也有」
  - 同名不同哈希 → 主份（优先级最高的源）+ 其余进 _variants/<name>@<source>/

优先级：hana-home 现行区 > dsh-home > hana-home 归档区
（现行区是活的，归档区是历史版本）

用法：
  python tools/bulk_skills.py --dry      # 只统计，不写盘
  python tools/bulk_skills.py            # 真搬
  python tools/bulk_skills.py --dry --json   # 机器可读
"""
import argparse
import hashlib
import json
import os
import shutil
import sys

# 源仓路径不写死：走环境变量（分号分隔的「标签=路径」列表），或同目录下的 _yd_roots.json（不入 git）。
# 写法示例：set YD_SKILL_ROOTS=hana-home=D:\\x\\skills;dsh-home=D:\\y\\35-skills
HERE = os.path.dirname(os.path.abspath(__file__))
DST = os.path.join(os.path.dirname(HERE), "10-skills", "技能库")

def load_roots():
    raw = os.environ.get("YD_SKILL_ROOTS", "").strip()
    if raw:
        out = []
        for i, item in enumerate(raw.split(";"), 1):
            if "=" not in item:
                continue
            tag, path = item.split("=", 1)
            out.append((tag.strip(), path.strip(), i))
        return out
    cfg = os.path.join(HERE, "_yd_roots.json")
    if os.path.exists(cfg):
        data = json.load(open(cfg, encoding="utf-8"))
        return [(d["tag"], d["path"], d.get("prio", i + 1)) for i, d in enumerate(data)]
    print("未配置源仓路径。两种方式任选：\n"
          "  1) 环境变量 YD_SKILL_ROOTS=\"标签=路径;标签=路径\"\n"
          "  2) 在 tools\\_yd_roots.json 写 [{\"tag\":\"...\",\"path\":\"...\",\"prio\":1}]（该文件不入 git）",
          file=sys.stderr)
    return []
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv"}
SKIP_FILES = {".DS_Store", "Thumbs.db"}

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def scan():
    """返回 {技能名: [ {source, dir, prio, hash, files, bytes}, ... ]}"""
    found = {}
    for tag, root, prio in load_roots():
        if not os.path.isdir(root):
            print(f"[warn] 源不存在，跳过: {root}")
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            if "SKILL.md" not in filenames:
                continue
            skill_dir = dirpath
            name = os.path.basename(skill_dir)
            n_files, n_bytes = 0, 0
            for dp, dns, fns in os.walk(skill_dir):
                dns[:] = [d for d in dns if d not in SKIP_DIRS]
                for fn in fns:
                    if fn in SKIP_FILES:
                        continue
                    fp = os.path.join(dp, fn)
                    try:
                        n_files += 1
                        n_bytes += os.path.getsize(fp)
                    except OSError:
                        pass
            entry = {
                "source": tag,
                "dir": skill_dir,
                "prio": prio,
                "hash": sha256_file(os.path.join(skill_dir, "SKILL.md")),
                "files": n_files,
                "bytes": n_bytes,
            }
            found.setdefault(name, []).append(entry)
            # 不剪枝：技能目录内可能还嵌着另一个技能（archive 里实测有），
            # 剪枝会漏。嵌套造成的重复复制另行处理（见 plan()）。
    return found


def plan(found):
    """决定主份与变体。返回 (mains, variants)"""
    mains, variants = [], []
    for name, entries in sorted(found.items()):
        entries = sorted(entries, key=lambda e: e["prio"])
        main = entries[0]
        mains.append({"name": name, **main, "also_at": [
            {"source": e["source"], "same_hash": e["hash"] == main["hash"]} for e in entries[1:]
        ]})
        for e in entries[1:]:
            variants.append({"name": name, **e, "main_source": main["source"]})
    return mains, variants


def copy_tree(src, dst, exclude_dirs=()):
    """复制整棵树，跳过缓存目录与指定的嵌套技能目录。返回复制的文件数。"""
    n = 0
    excl = {os.path.normcase(os.path.abspath(d)) for d in exclude_dirs}
    if os.path.exists(dst):
        shutil.rmtree(dst)
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        abs_here = os.path.normcase(os.path.abspath(dirpath))
        if abs_here in excl and abs_here != os.path.normcase(os.path.abspath(src)):
            dirnames[:] = []
            continue
        rel = os.path.relpath(dirpath, src)
        target_dir = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(target_dir, exist_ok=True)
        for fn in filenames:
            if fn in SKIP_FILES:
                continue
            try:
                shutil.copy2(os.path.join(dirpath, fn), os.path.join(target_dir, fn))
                n += 1
            except OSError as e:
                print(f"[warn] 复制失败 {fn}: {e}")
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    found = scan()
    mains, variants = plan(found)

    total_files = sum(m["files"] for m in mains) + sum(v["files"] for v in variants)
    total_bytes = sum(m["bytes"] for m in mains) + sum(v["bytes"] for v in variants)
    same_hash = sum(1 for m in mains for o in m["also_at"] if o["same_hash"])

    summary = {
        "skill_names": len(found),
        "mains": len(mains),
        "variants": len(variants),
        "duplicate_same_content": same_hash,
        "total_files": total_files,
        "total_mb": round(total_bytes / 1048576, 1),
        "by_source": {},
    }
    for m in mains:
        summary["by_source"][m["source"]] = summary["by_source"].get(m["source"], 0) + 1

    if a.json:
        print(json.dumps(summary, ensure_ascii=False, indent=1))
    else:
        print(f"唯一技能名 {summary['skill_names']}  主份 {summary['mains']}  变体 {summary['variants']}")
        print(f"其中同哈希重复（只留一份）{same_hash} 组")
        print(f"待复制 {total_files} 文件 / {summary['total_mb']} MB")
        print("主份来源分布: " + json.dumps(summary["by_source"], ensure_ascii=False))

    if a.dry:
        return 0

    os.makedirs(DST, exist_ok=True)
    vdir = os.path.join(DST, "_variants")
    # 找出每个主份内部的嵌套技能目录（它们的名字自成一个技能），复制时排除，避免重复
    all_dirs = {os.path.normcase(os.path.abspath(m["dir"])) for m in mains}
    nested_of = {}
    for m in mains:
        root = os.path.normcase(os.path.abspath(m["dir"]))
        inner = [d for d in all_dirs if d != root and d.startswith(root + os.sep)]
        if inner:
            nested_of[root] = [d for d in all_dirs if d in inner]
    if nested_of:
        print(f"  嵌套技能 {sum(len(v) for v in nested_of.values())} 处，复制时排除以免重复")

    copied = 0
    for i, m in enumerate(mains, 1):
        root = os.path.normcase(os.path.abspath(m["dir"]))
        copied += copy_tree(m["dir"], os.path.join(DST, m["name"]), nested_of.get(root, ()))
        if i % 100 == 0:
            print(f"  ... {i}/{len(mains)} 主份已复制")
    for v in variants:
        copied += copy_tree(v["dir"], os.path.join(vdir, f"{v['name']}@{v['source']}"))

    manifest = {
        "generated_by": "tools/bulk_skills.py",
        "rule": "同名同哈希留一份；同名不同哈希留主份 + _variants",
        "priority": [[t, i + 1] for i, (t, _p, _) in enumerate(load_roots())],  # 2026-12-15：写序位不写本机路径（之前会把主机绝对路径写进被跟踪的 manifest）
        "summary": summary,
        "entries": [
            {
                "name": m["name"],
                "source": m["source"],
                "files": m["files"],
                "bytes": m["bytes"],
                "skill_md_sha256": m["hash"][:16],
                "also_at": m["also_at"],
                "variants": [v["source"] for v in variants if v["name"] == m["name"]],
            }
            for m in mains
        ],
    }
    with open(os.path.join(DST, "_manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    print(f"完成：{len(mains)} 主份 + {len(variants)} 变体，复制 {copied} 文件")
    return 0


if __name__ == "__main__":
    sys.exit(main())
