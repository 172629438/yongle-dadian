# -*- coding: utf-8 -*-
"""compare_source.py — 反向校验：库里每条经验是否忠实于源库原文

**本库原创。** 不来自任何来源仓。

不是「我觉得搬对了」，是逐条算相似度并列出偏离最大的几条。
只读，不改任何文件。

用法：
  python tools/compare_source.py
  HANA_SRC=~/somewhere/experience python tools/compare_source.py   # 指定源目录
"""
import difflib
import os
import re
import sys

VAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "20-experience")
# 源目录：优先环境变量，否则用家目录下的默认位置；不写死任何绝对路径。
SRC = os.environ.get("HANA_SRC") or os.path.expanduser(
    os.path.join("~", ".hanako", "agents", "hanako", "experience"))

# 库文件名 -> 源文件名（只有同名的才有意义）
PAIRS = [
    ("输出质量与验证.md", "输出质量与验证.md"),
    ("代码审查.md", "代码审查.md"),
    ("工具与运行时.md", "工具与运行时.md"),
    ("语言与框架陷阱.md", "语言与框架陷阱.md"),
    ("模型协作.md", "模型协作.md"),
    ("工作流与协作.md", "工作流与协作.md"),
    ("记忆与定时任务治理.md", "记忆与定时任务治理.md"),
    ("安全与逆向.md", "安全与逆向.md"),
    ("数据与系统工程.md", "数据与系统工程.md"),
    ("前端与设计.md", "前端与设计.md"),
    ("文档与演示文稿.md", "文档与演示文稿.md"),
]

# 库里条目的编号形态：**E37-0002**：正文
VAULT_ITEM = re.compile(r"\*\*([A-Z]\d+-\d+)\*\*[：:]\s*(.+)")
# 源库条目形态：[E37-0002] [D1] 1. 正文
SRC_ITEM = re.compile(r"^\[([A-Z]\d+-\d+)\]\s*(.*)$")


def norm(s):
    """去掉 markdown 标记与空白，只留比较用的骨架"""
    s = re.sub(r"[*`_\[\]（）()【】]", "", s)
    s = re.sub(r"\s+", "", s)
    return s


def load_src(path):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = SRC_ITEM.match(line.strip())
            if m:
                # 同一编号可能多次出现（更新条目），保留最长的那条
                key, body = m.group(1), m.group(2)
                if key not in out or len(body) > len(out[key]):
                    out[key] = body
    return out


def load_vault(path):
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f, 1):
            m = VAULT_ITEM.search(line)
            if m:
                out.append((m.group(1), m.group(2), i))
    return out


def main():
    if not os.path.isdir(SRC):
        print(f"源目录不存在：{SRC}（用 HANA_SRC 指过去）—— 不跑，避免假绿。")
        return 2
    total = 0
    missing = []
    low = []
    for vname, sname in PAIRS:
        vp = os.path.join(VAULT, vname)
        sp = os.path.join(SRC, sname)
        if not (os.path.isfile(vp) and os.path.isfile(sp)):
            continue
        src = load_src(sp)
        items = load_vault(vp)
        print("\n=== %s（库内 %d 条）===" % (vname, len(items)))
        ratios = []
        for key, body, lineno in items:
            total += 1
            if key not in src:
                missing.append((vname, key, lineno))
                continue
            a, b = norm(body), norm(src[key])
            r = difflib.SequenceMatcher(None, a, b).ratio()
            # 库里的文本可能是源文的子串（缩略），或被加过长前缀
            if a and (a in b or b in a):
                r = max(r, 0.99)
            ratios.append((r, key, lineno))
            if r < 0.55:
                low.append((vname, key, lineno, round(r, 2), body[:60], src[key][:60]))
        if ratios:
            ratios.sort()
            avg = sum(x[0] for x in ratios) / len(ratios)
            print("  平均相似度 %.3f｜最低 %.3f（%s）｜≥0.80 的占 %.0f%%"
                  % (avg, ratios[0][0], ratios[0][1],
                     100.0 * sum(1 for x in ratios if x[0] >= 0.80) / len(ratios)))

    print("\n" + "=" * 60)
    print("总条目：%d" % total)
    if missing:
        print("\n源库里找不到对应编号（%d 条）——可能是跨文件合并或编号笔误：" % len(missing))
        for v, k, ln in missing[:20]:
            print("  %-22s %s (库内 L%d)" % (v, k, ln))
    if low:
        print("\n相似度 <0.55 的条目（%d 条）——改写幅度大，需人工确认是否失真：" % len(low))
        for v, k, ln, r, a, b in low[:20]:
            print("  [%s] %s L%d  r=%.2f" % (v, k, ln, r))
            print("     库：%s" % a)
            print("     源：%s" % b)
    if not missing and not low:
        print("\n全部条目均能在源库定位，且相似度均 ≥0.55。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
