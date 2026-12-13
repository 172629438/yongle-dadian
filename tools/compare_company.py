# -*- coding: utf-8 -*-
"""compare_company.py — 对比 Hana-company 的 C1~C15 经验域与库内已收域

**本文件为原创。**

⚠️ **已被 `tools/build_provenance.py` 取代，仅作旁证保留。**
原方法「只比编号集合」在实测中失效：两边是两套编号（C1-0001 vs E06-0001），
编号对不上不代表内容不同。现在用 2-gram 重叠系数按内容比对。

用途：判断两个仓的经验库是否同源，避免重复收。
方法：只比编号集合——编号相同即「同一条经验」，不比较正文（两边都可能是摘要）。

输出三类：
  两边都有（同源）
  只在 company（可能有互补内容）
  只在库内（本库独有，来自 Hana-home）

用法：python tools/compare_company.py
"""
import os
import re
import sys

VAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "20-experience")
# 源仓本地路径。**2026-12-13 修：去掉硬编码的 GitHub 账号名**。
_REPOS_DIR = os.environ.get("YD_REPOS_DIR", "")
COMPANY = os.environ.get("HANA_COMPANY_EXP") or (
    os.path.join(_REPOS_DIR, "Hana-company", "30-experience") if _REPOS_DIR else "")

# company 的 C 编号 -> 库内域名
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

ID = re.compile(r"\[?([A-Z]\d+-\d+)\]?")


def ids_of(path):
    if not os.path.isfile(path):
        return set()
    return set(ID.findall(open(path, encoding="utf-8", errors="replace").read()))


def main():
    if not os.path.isdir(COMPANY):
        print("找不到 company 经验目录：%s" % COMPANY)
        return 2
    print("%-26s %6s %6s %6s %6s" % ("域", "company", "库内", "共有", "仅company"))
    print("-" * 60)
    total_extra = 0
    for cname, vname in PAIRS:
        c = ids_of(os.path.join(COMPANY, cname))
        v = ids_of(os.path.join(VAULT, vname))
        if not c and not v:
            continue
        common = c & v
        only_c = c - v
        total_extra += len(only_c)
        print("%-26s %6d %6d %6d %6d" % (vname.replace(".md", ""), len(c), len(v),
                                         len(common), len(only_c)))
        if only_c and len(only_c) <= 8:
            print("    仅 company: %s" % ", ".join(sorted(only_c)))
    print("\n合计「只在 company」的编号：%d" % total_extra)
    print("（数大说明两个库各自积累，值得抽读；数小说明同源，不必重收）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
