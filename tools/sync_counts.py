#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_counts.py · 数字同步器

**本库原创。** 不来自任何来源仓。

为什么需要它：selfcheck.py 要求 INDEX.md 与 intake-log.md 里的数字与磁盘实测一致，
而每次新增/删除一个文件，就要四处联动改（INDEX 开头 / INDEX 末尾 / 台账表格 / 台账末尾）。
手改四次、忘一次就红。这是「证据锁」的代价，得用工具付。

设计原则（照 selfcheck.py 的立场）：**改数字是黄区动作，必须留痕。**
所以本脚本强制要求 --reason，并把「改前值 → 改成值」写进 intake-log 的变更留痕区。
没有 --reason 就只报告不修改，退出码 1。

用法：
  python tools/sync_counts.py --reason "新增 00-START.md"          # 改
  python tools/sync_counts.py                                      # 只报告差多少
"""
import argparse
import io
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".git", "__pycache__", "node_modules", "技能库", "_variants"}
# 与 tools/selfcheck.py 的 walk() 保持一致：技能库是外部收录内容，
# 算进「本库有多少文件」会让这个数字失去意义（13045 篇 md 里 99% 不是本库写的）。


def read(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()


def write(p, t):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)


def real_counts():
    """返回 (全库文件数, 全库 md 数, tools/ 下 py 数, 检查器数)。
    py 取 tools/ 口径，与 intake-log 历史口径一致（2026-12-13 前的 20/21 都是 tools 口径）。
    """
    files = 0
    mds = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            # 与 tools/selfcheck.py 的 walk() 完全一致：下划线开头的 .txt/.json 是临时/本机配置，不计入
            if f.startswith("_") and f.endswith((".txt", ".json")):
                continue
            # 2026-12-16（应 R-16）：95-feedback/inbox/ 的外来审查报告不算库体数字（README 仍算）
            rel = os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, "/")
            # 2026-12-24：已处理/ 下的归档审查报告同样不算库体数字（inbox→已处理 搬家不改计数口径）
            if (rel.startswith("95-feedback/inbox/") or rel.startswith("95-feedback/已处理/")) and not rel.endswith("README.md"):
                continue
            files += 1
            if f.endswith(".md"):
                mds += 1
    tools_py = len([f for f in os.listdir(os.path.join(ROOT, "tools")) if f.endswith(".py")])
    checkers = len([f for f in os.listdir(os.path.join(ROOT, "tools"))
                    if f.endswith(".py") and f != "intake.py"])
    return files, mds, tools_py, checkers


def reading_counts():
    """可读主集 md / _variants 副本 / 全库 md —— 与 reading_ledger.scan() 同口径。
    2026-12-24：原来这三组数字靠人工写死（6 处，改一处漏五处）；现改为脚本现算。
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "reading_ledger", os.path.join(ROOT, "tools", "reading_ledger.py"))
    rl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rl)
    rows = rl.scan()
    readable = len(rows)
    lv = {1: 0, 2: 0, 3: 0}
    for _rel, _level in rows:
        if _level in lv:
            lv[_level] += 1
    variants = 0
    allmd = 0
    for dp, dn, fn in os.walk(ROOT):
        if ".git" in dp.split(os.sep):
            continue
        for f in fn:
            if f.endswith(".md"):
                allmd += 1
                if "_variants" in dp.split(os.sep):
                    variants += 1
    return readable, variants, allmd, lv


def _num_out(old, new):
    """保持原格式：带千位逗号的继续带，不带的继续不带。"""
    return f"{new:,}" if "," in old else str(new)


def sync_reading_text(text, readable, variants, allmd, lv=None):
    """把可读主集 / 变体 / 全库 md 三类数字改成实测值（就地正则，不增删句子）。"""
    # 「10258 篇可读 md」→ 可读主集
    text = re.sub(r"(\d[\d,]*)(\s*篇可读\s*md)",
                  lambda m: _num_out(m.group(1), readable) + m.group(2), text)
    # 「「读完 10258 篇」」→ 可读主集（带引号的才是指全主集；不带引号的「读完 183 篇」是 L1）
    text = re.sub(r"(「读完\s*)(\d[\d,]*)(\s*篇」)",
                  lambda m: m.group(1) + _num_out(m.group(2), readable) + m.group(3), text)
    # 「10,258 是可读主集」→ 可读主集
    text = re.sub(r"(\d[\d,]*)(\s*是可读主集)",
                  lambda m: _num_out(m.group(1), readable) + m.group(2), text)
    # 「`_variants/` 的 4,597」→ 变体
    text = re.sub(r"(_variants/`?\s*(?:的|里)?\s*)(\d[\d,]*)",
                  lambda m: m.group(1) + _num_out(m.group(2), variants), text)
    # 「另 4,597 份 `_variants/` 副本」→ 变体
    text = re.sub(r"(另\s*)(\d[\d,]*)(\s*份\s*`_variants/`\s*副本)",
                  lambda m: m.group(1) + _num_out(m.group(2), variants) + m.group(3), text)
    # 「全库 md 实为 14,858 篇」/「含 inbox 审稿）14,858 篇」→ 全库 md
    text = re.sub(r"(实为\s*)(\d[\d,]*)(\s*篇)",
                  lambda m: m.group(1) + _num_out(m.group(2), allmd) + m.group(3), text)
    text = re.sub(r"(含 inbox 审稿）)(\d[\d,]*)(\s*篇)",
                  lambda m: m.group(1) + _num_out(m.group(2), allmd) + m.group(3), text)
    # 2026-12-24 晚补：L1/L2/L3 分级数 + 「N 篇 md」写法（此前没覆盖 → SECURITY.md 入账后漂 1）
    if lv:
        text = re.sub(r"(L1 必读\s*)(\d[\d,]*)",
                      lambda m: m.group(1) + _num_out(m.group(2), lv[1]), text)
        text = re.sub(r"(L2 技能正文\s*)(\d[\d,]*)",
                      lambda m: m.group(1) + _num_out(m.group(2), lv[2]), text)
        text = re.sub(r"(L3 参考资料\s*)(\d[\d,]*)",
                      lambda m: m.group(1) + _num_out(m.group(2), lv[3]), text)
        text = re.sub(r"(\|\s*\*\*L1\*\*\s*\|\s*)(\d[\d,]*)",
                      lambda m: m.group(1) + _num_out(m.group(2), lv[1]), text)
        text = re.sub(r"(\|\s*\*\*L2\*\*\s*\|\s*)(\d[\d,]*)",
                      lambda m: m.group(1) + _num_out(m.group(2), lv[2]), text)
        text = re.sub(r"(\|\s*\*\*L3\*\*\s*\|\s*)(\d[\d,]*)",
                      lambda m: m.group(1) + _num_out(m.group(2), lv[3]), text)
    text = re.sub(r"(\d[\d,]*)(\s*篇\s*md)",
                  lambda m: _num_out(m.group(1), readable) + m.group(2), text)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reason", help="为什么改（必填才会真正写入）")
    args = ap.parse_args()

    files, mds, pys, checkers = real_counts()
    print(f"实测：{files} 文件 / {mds} md / tools {pys} py / {checkers} 检查器（不含 intake.py）")

    idx_p = os.path.join(ROOT, "INDEX.md")
    log_p = os.path.join(ROOT, "90-meta", "intake-log.md")
    idx, log = read(idx_p), read(log_p)
    orig_idx, orig_log = idx, log

    # 1) INDEX 开头声明
    m = re.search(r"(\d+)\s*个文件（\s*(\d+)\s*份\s*md）", idx)
    if not m:
        print("FAIL INDEX.md 找不到『N 个文件（M 份 md）』声明，无法同步")
        return 1
    old_files, old_mds = int(m.group(1)), int(m.group(2))
    idx = idx[:m.start()] + f"{files} 个文件（{mds} 份 md）" + idx[m.end():]

    # 2) INDEX 末尾『当前 N 个 md』（可能不存在）
    idx = re.sub(r"当前：\s*(\d+)\s*个\s*md", f"当前：{mds} 个 md", idx)

    # 2b) INDEX 末尾「当前：N 个文件 / M 个 md」（2026-12-24 补：这句是另一种写法，
    #     上面两条正则都没覆盖 → 曾漂移成 245/187 没人管）
    idx = re.sub(r"当前：\s*(\d+)\s*个文件\s*/\s*(\d+)\s*个?\s*md",
                 f"当前：{files} 个文件 / {mds} 个 md", idx)

    # 3) 台账表格
    log = re.sub(r"(\|\s*文件总数\s*\|\s*)\d+", r"\g<1>%d" % files, log)
    log = re.sub(r"(\|\s*md\s*\|\s*)\d+", r"\g<1>%d" % mds, log)
    log = re.sub(r"(\|\s*py\s*\|\s*)\d+", r"\g<1>%d" % pys, log)

    # 4) 台账末尾「当前实测：…」
    log = re.sub(r"当前实测：\d+ 个 md / \d+ 文件 / \d+ 个 py / \d+ 个检查器",
                 f"当前实测：{mds} 个 md / {files} 文件 / {pys} 个 py / {checkers} 个检查器", log)

    # 5) QUICKSTART 里的同一口径数字（2026-12-13 补：selfcheck 只管 INDEX 与 intake-log，
    #    QUICKSTART 与 README 的数字无人管——实测漂移过 133→190）
    qs_changed = False
    qs_p = os.path.join(ROOT, "QUICKSTART.md")
    qs2 = None
    if os.path.isfile(qs_p):
        qs = read(qs_p)
        qs2 = re.sub(r"\*\*\d+ 个文件（\d+ 份 md）",
                     f"**{files} 个文件（{mds} 份 md）", qs)
        if qs2 != qs:
            qs_changed = True

    # 6) 可读主集 / 变体 / 全库 md（2026-12-24 起脚本生成——原来 6 处人工写死）
    try:
        readable, variants, allmd, lv = reading_counts()
    except Exception as e:
        print("reading_counts 失败：%r" % (e,))
        readable = variants = allmd = lv = None
    r_writes = []
    if readable is not None:
        idx = sync_reading_text(idx, readable, variants, allmd, lv)
        for fn in ("00-START.md", "00-必修课.md", "README.md",
                   "95-feedback/给审查agent的启动指令.md"):
            rf = os.path.join(ROOT, fn)
            if os.path.isfile(rf):
                before = read(rf)
                after = sync_reading_text(before, readable, variants, allmd, lv)
                if after != before:
                    r_writes.append((rf, after))

    changed = []
    if idx != orig_idx:
        changed.append("INDEX.md")
    if log != orig_log:
        changed.append("90-meta/intake-log.md")
    if qs_changed:
        changed.append("QUICKSTART.md")
    for rf, _after in r_writes:
        changed.append(os.path.basename(rf))

    if not changed:
        print("五处声明已与实测一致，无需改动")
        return 0

    if not args.reason:
        print("需要改动：" + " / ".join(changed))
        print("这是黄区动作（改台账数字），必须给 --reason 并留痕。未写入。")
        return 1

    # 追加变更留痕（插在台账末尾「当前实测」段之后的第一条留痕之前，保持倒序阅读习惯）
    stamp = date.today().isoformat()
    note = (f"\n**变更留痕（{stamp}·sync_counts）**：{args.reason}。"
            f"改前值 {old_files} 文件 / {old_mds} md；实测值 {files} 文件 / {mds} md / {pys} py / {checkers} 检查器。\n")
    anchor = "**变更留痕"
    if anchor in log:
        i = log.index(anchor)
        log = log[:i] + note.lstrip("\n") + "\n" + log[i:]
    else:
        log = log.rstrip() + "\n" + note

    write(idx_p, idx)
    write(log_p, log)
    if qs_changed and qs2 is not None:
        write(qs_p, qs2)
    for rf, after in r_writes:
        write(rf, after)
    print("已同步：" + " / ".join(changed) + "（留痕已写入 intake-log）")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
