#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""intake.py · 收录器

把源仓的文件收进 Agent 永乐大典：加来源头、做机械脱敏、写目标路径、记台账。

用法：
  python tools/intake.py --list specs.txt            # 按清单批量收录
  python tools/intake.py --src-repo X --src A.md --dst 40-methods/B.md --mode full
  python tools/intake.py --scan                       # 只做脱敏扫描，不写文件

清单格式（每行一条，制表符分隔）：
  <源仓名>\t<源仓内相对路径>\t<目标相对路径>\t<收录方式>\t<备注>
收录方式：
  full   原文（只脱敏，不改内容）
  note   原文 + 文末编者注占位
  part   摘录（由调用方给出摘录范围，本工具不猜）
"""
import argparse
import os
import re
import sys
import json
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 源仓名 → 本地克隆路径。
# 本机路径不写进库：用环境变量 YD_REPOS_DIR 指向放置克隆的目录，
# 目录内按仓名建子目录（Hana-home / Hana-company / DSH-home / DSH-company）。
_REPO_NAMES = ["Hana-home", "Hana-company", "DSH-home", "DSH-company"]
_REPOS_DIR = os.environ.get("YD_REPOS_DIR", "")
REPOS = {n: os.path.join(_REPOS_DIR, n) for n in _REPO_NAMES} if _REPOS_DIR else {}

# 脱敏规则：顺序敏感，先长后短
RULES = [
    # 路径
    (r"C:\\Users\\[A-Za-z0-9_]+\\.hanako", "%AGENT_HOME%"),
    (r"C:\\Users\\[A-Za-z0-9_]+\\\.agents", "%AGENT_HOME%"),
    (r"%HANAKO%", "%AGENT_HOME%"),
    (r"D:\\DS\s?work", "%WORKBENCH%"),
    (r"D:\\待开发", "%PROJECTS%"),
    (r"C:\\Users\\[A-Za-z0-9_]+", "%USER_HOME%"),
    # 凭据
    (r"sk-[A-Za-z0-9]{16,}", "sk-[REDACTED]"),
    (r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}", "[REDACTED-JWT]"),
    (r"\b[0-9a-f]{32,64}\b", "[REDACTED-TOKEN]"),
    (r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", "[REDACTED-EMAIL]"),
    # 具体称呼
    (r"小老板", "用户"),
]

# 命中即拒绝收录的强信号（凭据类）
BLOCK_PATTERNS = [
    r"BEGIN (RSA |OPENSSH |EC )?PRIVATE KEY",
    r"ghp_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
]


def sanitize(text):
    hits = []
    for pat, rep in RULES:
        new, n = re.subn(pat, rep, text)
        if n:
            hits.append((pat, n))
        text = new
    return text, hits


def blocked(text):
    return [p for p in BLOCK_PATTERNS if re.search(p, text)]


def make_header(dst, repo, src, day, mode, sanit):
    """按目标文件扩展名选头格式。

    曾经所有文件都用 HTML 注释头，结果两个 .py 工具一跑就 SyntaxError——
    中文冒号进了代码。**文档与代码不能用同一种注释语法。**
    """
    fields = [("来源仓", repo), ("原路径", src), ("收录日期", day),
              ("收录方式", mode), ("脱敏", sanit)]
    ext = os.path.splitext(dst)[1].lower()
    if ext == ".py":
        prefix = "# "
    elif ext in (".js", ".mjs", ".cjs", ".ts"):
        prefix = "// "
    else:
        prefix = None
    if prefix:
        return "\n".join(f"{prefix}{k}：{v}" for k, v in fields) + "\n\n"
    return "<!--\n" + "\n".join(f"{k}：{v}" for k, v in fields) + "\n-->\n\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src-repo")
    ap.add_argument("--src")
    ap.add_argument("--dst")
    ap.add_argument("--mode", default="full")
    ap.add_argument("--list")
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    specs = []
    if args.list:
        with open(args.list, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split("\t")
                if len(parts) < 4:
                    print(f"[SKIP] 格式不足 4 列: {line}")
                    continue
                specs.append({
                    "repo": parts[0], "src": parts[1], "dst": parts[2],
                    "mode": parts[3], "note": parts[4] if len(parts) > 4 else "",
                })
    elif args.src_repo and args.src and args.dst:
        specs.append({"repo": args.src_repo, "src": args.src, "dst": args.dst,
                      "mode": args.mode, "note": ""})
    else:
        ap.error("需要 --list 或 --src-repo/--src/--dst")

    report = []
    for s in specs:
        repo_root = REPOS.get(s["repo"])
        if not repo_root:
            report.append({"dst": s["dst"], "status": "fail", "why": f"未知仓 {s['repo']}"})
            continue
        src_path = os.path.join(repo_root, s["src"].replace("/", os.sep))
        if not os.path.exists(src_path):
            report.append({"dst": s["dst"], "status": "fail", "why": "源文件不存在"})
            continue
        try:
            with open(src_path, encoding="utf-8", errors="replace") as f:
                raw = f.read()
        except Exception as e:
            report.append({"dst": s["dst"], "status": "fail", "why": f"读失败 {e}"})
            continue

        b = blocked(raw)
        if b:
            report.append({"dst": s["dst"], "status": "block", "why": f"命中凭据模式 {b}"})
            continue

        # 记录脱敏命中：只写类别与总次数，不写命中串本身
        # （命中串若写进文件头，会被下一轮扫描当成残留，形成永远修不完的假阳性）
        text, hits = sanitize(raw)
        total_hits = sum(n for _, n in hits)
        sanit_note = f"{len(hits)} 类 / {total_hits} 处已替换" if hits else "无命中"

        if args.scan:
            report.append({"dst": s["dst"], "status": "scan", "clean": not hits,
                           "hits": sanit_note, "bytes": len(raw.encode("utf-8"))})
            continue

        header = make_header(s["dst"], s["repo"], s["src"], date.today().isoformat(),
                             s["mode"], sanit_note)
        out = header + text

        dst_path = os.path.join(ROOT, s["dst"].replace("/", os.sep))
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        if args.dry_run:
            report.append({"dst": s["dst"], "status": "dry", "sanit": sanit_note,
                           "bytes": len(out.encode("utf-8"))})
            continue
        with open(dst_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
        report.append({"dst": s["dst"], "status": "ok", "sanit": sanit_note,
                       "bytes": len(out.encode("utf-8"))})

    # 2026-12-15：--scan 也是正常完成（之前漏了 scan，导致 --scan 恒 exit 1）
    ok = sum(1 for r in report if r["status"] in ("ok", "dry", "scan"))
    print(json.dumps({"total": len(report), "ok": ok, "detail": report},
                     ensure_ascii=False, indent=1))
    return 0 if ok == len(report) else 1


if __name__ == "__main__":
    sys.exit(main())
