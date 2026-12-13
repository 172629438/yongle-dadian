#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
normalize_eol.py · 行尾归一器

**本库原创。** 不来自任何来源仓。

为什么需要它：`.gitattributes` 已经写了 `* text=auto eol=lf`，但那条只在 **checkout 时**生效。
任何在 git 之外写入的文件（编辑器、脚本、agent 写入）都会带 CRLF 落盘，于是：
  · 工作区是 CRLF、仓库里存的是 LF；
  · `verify_remote.py` 逐文件比 SHA-256 时会报「内容不同」，但那是行尾差异，不是内容差异；
  · 每次推送后自证都是 False，久而久之就没人看这个信号了。

2026-12-13 实测：推送后 verify_remote 报 32 个文件内容差异，逐个查全是 CRLF vs LF。

用法：
  python tools/normalize_eol.py            # 修：把所有 CRLF 改成 LF
  python tools/normalize_eol.py --check    # 只报不修，有 CRLF 退出码 1（给 CI / 提交前用）
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "__pycache__", "node_modules"}
TEXT_EXT = {".md", ".py", ".txt", ".json", ".yaml", ".yml", ".tsv", ".html", ".css", ".js", ".mjs", ".ps1", ".sh"}


def main():
    check_only = "--check" in sys.argv
    changed = []
    scanned = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            ext = os.path.splitext(f)[1].lower()
            if ext not in TEXT_EXT:
                continue
            p = os.path.join(dp, f)
            scanned += 1
            with io.open(p, "rb") as fh:
                raw = fh.read()
            if b"\r\n" not in raw:
                continue
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            n = raw.count(b"\r\n")
            changed.append((rel, n))
            if not check_only:
                with io.open(p, "wb") as fh:
                    fh.write(raw.replace(b"\r\n", b"\n"))

    print(f"扫描 {scanned} 个文本文件，含 CRLF 的 {len(changed)} 个")
    for rel, n in changed[:50]:
        print(f"  {rel}  （{n} 处 CRLF）")
    if len(changed) > 50:
        print(f"  …另有 {len(changed) - 50} 个")
    if check_only:
        if changed:
            print("FAIL 存在 CRLF，跑 python tools/normalize_eol.py 修")
            return 1
        print("OK 全部 LF")
        return 0
    if changed:
        print("已全部转为 LF（内容一字未改，只动行尾）")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
