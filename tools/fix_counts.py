# -*- coding: utf-8 -*-
"""fix_counts.py — 把各域文件的「收录 N 条 / 剔除 M 条」改成实测值

**本库原创。** 不来自任何来源仓。

起因：2026-12-13 复核员指出数字行与正文实际条目数不符（前端少报 16 条）。
根因：写的时候按小节估算，没真数。

**重要**：一个域文件可能「另收自其它源文件」，所以「收录」只算**本源文件里
存在的编号**，不能拿库内全部编号去减——那会把外部来源算进去，虚高。

只改数字行，不动正文。

用法：python tools/fix_counts.py
"""
import os
import re
import sys

VAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "20-experience")
SRC = os.environ.get("HANA_SRC") or os.path.expanduser(
    os.path.join("~", ".hanako", "agents", "hanako", "experience"))

FILES = [
    "输出质量与验证", "代码审查", "工具与运行时", "语言与框架陷阱",
    "模型协作", "工作流与协作", "记忆与定时任务治理", "安全与逆向",
    "数据与系统工程", "前端与设计", "文档与演示文稿",
]

ID_RE = re.compile(r"\*\*([A-Z]\d+-\d+)\*\*")
NUM_LINE = re.compile(
    r"原文\s*(\d+)\s*条\s*→\s*收录\s*(\d+)\s*条[^→\n]*→\s*剔除\s*(\d+)\s*条(?:\uff08[^\uff09]*\uff09)?")
SRC_ITEM = re.compile(r"^\[([A-Z]\d+-\d+)\]", re.M)


def src_ids(path):
    if not os.path.isfile(path):
        return set()
    return set(SRC_ITEM.findall(open(path, encoding="utf-8", errors="replace").read()))


def main():
    if not os.path.isdir(SRC):
        print(f"源目录不存在：{SRC}（用 HANA_SRC 指过去）—— 不跑，避免假绿。")
        return 2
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
        src = src_ids(os.path.join(SRC, name + ".md"))
        ids = set(ID_RE.findall(txt))
        if src:
            kept_in_src = len(ids & src)
            extra = len(ids - src)
        else:
            kept_in_src, extra = len(ids), 0
        real_cut = max(src_total - kept_in_src, 0)
        tail = "（另收自其它源 %d 条）" % extra if extra else ""
        old = m.group(0)
        new = "原文 %d 条 → 收录 %d 条 → 剔除 %d 条%s" % (src_total, kept_in_src, real_cut, tail)
        if new != old:
            txt = txt.replace(old, new, 1)
            open(p, "w", encoding="utf-8", newline="\n").write(txt)
            print("[fixed] %-20s %s   →   %s" % (name, old, new))
            changed += 1
        else:
            print("[ok]    %-20s %s" % (name, new))
    print("\n共修改 %d 份。" % changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
