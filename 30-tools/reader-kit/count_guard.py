# -*- coding: utf-8 -*-
"""count_guard.py —— 扫报告里的裸计数

来源：本机（金轮）自研 · 2026-12-14 收入本库 reader-kit。无第三方依赖，可单独拷走。

规则：任何计数（行|项|个|次|字|%|B|KB|MB|GB|条）在同一句或相邻句里，
必须带 [双测] 或 [单测:<工具名>] 标记。无标记 = 该段不算完成。

为什么要这条规则：报告里写「改了 24 个文件」，读者无法分辨这是数出来的
还是估出来的。一旦允许估，所有数字都失去证据属性。

用法：
  python count_guard.py <file.md>
  python count_guard.py <file.md> --show      # 打印每条命中

退出码：0 = 无裸计数；1 = 有裸计数；2 = 文件读不了。

## 怎么验证这个工具自己是对的（two-sample 自检）

  A 该过：造一个 md，数字都带标记 → 期望 exit 0
  B 该报：同一份去掉标记 → 期望 exit 1

  命令：
    printf '改了 24 个文件 [双测]\n' > g.md && python count_guard.py g.md
    printf '改了 24 个文件\n'        > b.md && python count_guard.py b.md

  只跑 A 不算验证——永远返回 PASS 的检查器和真检查器外形一样。

## 已知边界

- 只按「行」判断窗口，跨行的长句会漏；这是有意的取舍（宁可少报不误报）。
- 白名单机制没有内置。确实属于叙述性的数字（「三小时」「第一步」）也会被报，
  这是设计的代价：报多了你会去改措辞，漏报了你不会发现。
"""
import argparse
import re
import sys

PATTERN = re.compile(r"(\d[\d,\.]*)\s*(行|项|个|次|字|%|B|KB|MB|GB|条|目录|轮)")
MARK_DOUBLE = re.compile(r"\[双测\]")
MARK_SINGLE = re.compile(r"\[单测:[^\]]+\]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args()

    try:
        text = open(args.path, encoding="utf-8").read()
    except Exception as e:
        print(f"读文件失败: {e}")
        return 2

    lines = text.split("\n")
    bare = []
    marked = 0
    for i, line in enumerate(lines, 1):
        for m in PATTERN.finditer(line):
            window = line
            if i < len(lines):
                window += lines[i]
            if MARK_DOUBLE.search(window) or MARK_SINGLE.search(window):
                marked += 1
            else:
                bare.append((i, m.group(0), line.strip()[:90]))

    total = len(bare) + marked
    rate = (len(bare) / total * 100) if total else 0.0
    print(f"文件: {args.path}")
    print(f"计数总数 {total}  已标记 {marked}  裸计数 {len(bare)}  缺失率 {rate:.1f}%")
    if bare and args.show:
        print("\n未标记清单：")
        for ln, tok, ctx in bare:
            print(f"  行{ln:>4}  {tok:<10} {ctx}")
    elif bare:
        print("\n前 8 条（--show 看全部）：")
        for ln, tok, ctx in bare[:8]:
            print(f"  行{ln:>4}  {tok:<10} {ctx}")
    return 0 if not bare else 1


if __name__ == "__main__":
    sys.exit(main())
