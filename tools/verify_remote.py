#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_remote.py · 上传后自证

**本文件为原创。** 判据来自一次真实假警报（见 90-meta/intake-log.md §六）。

推送之后，从远端重新 clone 一份，与本地逐文件比 SHA-256。
判据只有一条：**REMOTE_EQ_LOCAL: True**

为什么不能只看 git push 成功：
  - push 成功只说明对象传过去了，不说明 checkout 出来的内容是对的
  - Windows 上 core.autocrlf 会把 LF 转成 CRLF，导致「哈希全不同」的假警报
  - 只有逐字节比对才能区分「真不一致」与「换行符差异」

用法：
  python tools/verify_remote.py
  python tools/verify_remote.py --repo <url> --branch master
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "__pycache__", "node_modules"}


TEXT_EXT = {".md", ".py", ".txt", ".json", ".yaml", ".yml", ".js", ".mjs", ".ts",
            ".css", ".html", ".svg", ".sh", ".ps1", ".tmp", ".csv", ".toml", ".cfg", ".ini"}


def snap(root, text_mode=False):
    """文件 → sha256。

    text_mode=True 时先把 CRLF 归一成 LF 再算。为什么要两种模式：
    `.gitattributes` 写着 `*.md text eol=lf`，提交时 CRLF→LF 存储，检出也是 LF；
    本地工作区如果还是 CRLF，逐字节比必然不同——那是换行，不是内容差。
    只跑字节模式会造出大批假不一致；只跑文本模式会漏掉二进制差异。

    「是不是文本」不靠后缀表判断（.cjs / .jsx / 无后缀的脚本都会漏），
    直接看内容：不含 NUL 字节就当文本——这是 `git` 自己用的同一条判据。
    """
    d = {}
    for dp, dn, fn in os.walk(root):
        dn[:] = [x for x in dn if x not in SKIP_DIRS]
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            with open(p, "rb") as fh:
                data = fh.read()
            if text_mode and b"\x00" not in data[:8192]:
                data = data.replace(b"\r\n", b"\n")
            d[rel] = hashlib.sha256(data).hexdigest()
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=None)
    ap.add_argument("--branch", default="master")
    args = ap.parse_args()

    repo = args.repo
    if not repo:
        r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT,
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("FAIL: 本地仓库没有 origin 远端")
            return 1
        repo = r.stdout.strip()

    tmp = tempfile.mkdtemp(prefix="verify_yd_")
    target = os.path.join(tmp, "clone")
    try:
        r = subprocess.run(["git", "clone", "--depth", "1", "--branch", args.branch,
                            repo, target], capture_output=True, text=True)
        if r.returncode != 0:
            print("FAIL: clone 失败\n" + r.stderr[-800:])
            return 1

        a, b = snap(ROOT), snap(target)
        only_local = sorted(set(a) - set(b))
        only_remote = sorted(set(b) - set(a))
        diff = sorted(k for k in set(a) & set(b) if a[k] != b[k])

        # 字节不同的，再跑一次文本模式：换行归一后如果一致，就不算内容差
        text_diff, eol_only = [], []
        if diff:
            at, bt = snap(ROOT, True), snap(target, True)
            for k in diff:
                if at.get(k) == bt.get(k):
                    eol_only.append(k)
                else:
                    text_diff.append(k)

        res = {
            "repo": repo, "branch": args.branch,
            "local": len(a), "remote": len(b),
            "only_local": only_local,
            "only_remote": only_remote,
            "content_diff": diff,
            "eol_only": len(eol_only),
            "real_diff": text_diff,
        }
        print(json.dumps(res, ensure_ascii=False, indent=1))
        ok = not only_local and not only_remote and not text_diff
        print("REMOTE_EQ_LOCAL:", ok,
              f"（字节差 {len(diff)} 个，换行归一后一致 {len(eol_only)} 个，真差 {len(text_diff)} 个）")
        return 0 if ok else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
