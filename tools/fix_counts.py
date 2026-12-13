# -*- coding: utf-8 -*-
"""fix_counts.py — 把各域文件的「收录 N 条 / 剔除 M 条」改成实测值

**本库原创。** 不来自任何来源仓。

起因：2026-12-13 复核员指出数字行与正文实际条目数不符（前端少报 16 条）。
根因：写的时候按小节估算，没真数。
本脚本按 `**E..-....**` 的实际出现次数重算，并保持「原文 = 收录 + 剔除」自洽。
只改数字行，不动正文。
"""
import os
import re
import sys

VAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "20-experience")

FILES = [
    "输出质量与验证", "代码审查", "工具与运行时", "语言与框架陷阱",
    "模型协作", "工作流与协作", "记忆与定时任务治理", "安全与逆向",
    "数据与系统工程", "前端与设计", "文档与演示文稿",
]

ID_RE = re.compile(r"\*\*([A-Z]\d+-\d+)")
NUM_LINE = re.compile(r"原文\s*(\d+)\s*条\s*→\s*收录\s*(\d+)\s*条[^→]*→\s*剔除\s*(\d+)\s*条")


def main():
    changed = 0
    for name in FILES:
        p = os.path.join(VAULT, name + ".md")
        if not os.path.isfile(p):
            continue
        txt = open(p, encoding="utf-8").read()
        m = NUM_LINE.search(txt)
        if not m:
            print("[skip] %s：找不到数字行" % name)
            continue
        src_total = int(m.group(1))
        real_kept = len(set(ID_RE.findall(txt)))
        real_cut = src_total - real_kept
        old = m.group(0)
        new = "原文 %d 条 → 收录 %d 条 → 剔除 %d 条" % (src_total, real_kept, real_cut)
        if new != old:
            txt = txt.replace(old, new, 1)
            open(p, "w", encoding="utf-8", newline="\n").write(txt)
            print("[fixed] %-22s %s   →   %s" % (name, old, new))
            changed += 1
        else:
            print("[ok]    %-22s %s" % (name, new))
    print("\n共修改 %d 份。" % changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
