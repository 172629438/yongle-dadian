# -*- coding: utf-8 -*-
"""diff_by_text.py — 按内容指纹比对两个经验库，找出「只在 company」的条目

**本文件为原创。**

为什么不用编号：两个仓用两套编号（C1-0001 vs E06-0001），编号比不出重叠。
为什么不用全文相似度：太慢且会被措辞差异干扰。
本脚本用**前 40 个有效字符**做指纹（去空白、去标点），够稳定又不误配。

用法：python tools/diff_by_text.py
"""
import os
import re
import sys

VAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "20-experience")
# 源仓本地路径。**2026-12-13 修：去掉硬编码的 GitHub 账号名**。
_REPOS_DIR = os.environ.get("YD_REPOS_DIR", "")
COMPANY = os.environ.get("HANA_COMPANY_EXP") or (
    os.path.join(_REPOS_DIR, "Hana-company", "30-experience") if _REPOS_DIR else "")

PAIRS = [
    ("C1-代码审查与修复.md", "代码审查.md"),
    ("C2-语言与框架陷阱.md", "语言与框架陷阱.md"),
    ("C3-工具与运行时.md", "工具与运行时.md"),
    ("C5-文档与演示.md", "文档与演示文稿.md"),
    ("C7-模型协作.md", "模型协作.md"),
    ("C8-安全与逆向.md", "安全与逆向.md"),
    ("C10-记忆与任务治理.md", "记忆与定时任务治理.md"),
    ("C11-输出质量与验证.md", "输出质量与验证.md"),
    ("C12-数据与系统工程.md", "数据与系统工程.md"),
    ("C13-前端与设计.md", "前端与设计.md"),
    ("C15-工作流与协作.md", "工作流与协作.md"),
]

# company 条目：[C1-0001] 正文……
C_ITEM = re.compile(r"\[([A-Z]\d+-\d+)\]\s*(.+)")
# 库内条目：- **E06-0001**：正文  /  **零散-0N**：正文
V_ITEM = re.compile(r"\*\*([A-Z0-9][\w\-]*)\*\*[：:]\s*(.+)")


def fp(s):
    """指纹：去掉标记与标点，取前 40 个字符"""
    s = re.sub(r"<!--.*?-->", "", s)
    s = re.sub(r"[*`_\[\]【】（）()，。；：、\s>#]", "", s)
    return s[:40]


def collect(path, pat):
    out = []
    if not os.path.isfile(path):
        return out
    for line in open(path, encoding="utf-8", errors="replace"):
        m = pat.search(line)
        if m:
            out.append((m.group(1), fp(m.group(2))))
    return out


def main():
    if not os.path.isdir(COMPANY):
        print("找不到 company 经验目录")
        return 2
    total_only = 0
    for cname, vname in PAIRS:
        c = collect(os.path.join(COMPANY, cname), C_ITEM)
        v = collect(os.path.join(VAULT, vname), V_ITEM)
        v_fps = {f for _, f in v if f}
        only = [(cid, f) for cid, f in c if f and f not in v_fps]
        # 指纹前缀包含也算命中（库内可能截得更短）
        still = []
        for cid, f in only:
            if any(f[:20] in x or x[:20] in f for x in v_fps if x):
                continue
            still.append((cid, f))
        total_only += len(still)
        print("%-24s company镜像%3d 库内%3d  只在company %3d" %
              (vname.replace(".md", ""), len(c), len(v), len(still)))
        for cid, f in still[:6]:
            print("    %s  %s…" % (cid, f[:34]))
        if len(still) > 6:
            print("    …… 另 %d 条" % (len(still) - 6))
    print("\n合计只在 company 的条目：%d" % total_only)
    return 0


if __name__ == "__main__":
    sys.exit(main())
