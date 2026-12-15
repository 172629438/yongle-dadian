# -*- coding: utf-8 -*-
"""retitle.py — 全量补录后统一各域文件头口径、条数与过时剔除清单

**本文件为原创。**

## 为什么需要
2026-12-13 全量补录后，各域文件头仍写着「N 条原条目中选 M 条」，
以及一整张「按范围剔除」的旧表（如「E14-0001 ～ 0010 属单一平台细节」）。
这些表述与现状矛盾：那些条目已经补回来了。

## 做什么
1. 标题条数按实测 `- **` 行数重写
2. `收录方式` 行统一为「全量收录 + 失效剔除」
3. 旧「剔除清单与理由」块替换为指向 `90-meta/backfill-log.md` 的一行（C2 的复核版保留）
4. 删除过时的「## 数字」节（数字并入 backfill-log 与本文件头）

## 用法
    python tools/retitle.py            # 预览
    python tools/retitle.py --write
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.path.join(ROOT, "20-experience")

GUIDE = (
    "## 剔除记录\n\n"
    "> 原「按范围剔除」清单已于 2026-12-13 全量补录后失效（被剔条目已全部补回）。\n"
    "> 现存剔除项只剩两类：**对象已明确失效**与**无判据的空条目**，\n"
    "> 逐条处置见 `90-meta/backfill-log.md` 第五节。\n"
)

# 只处理十一个域文件。其余（错误台账 / 技能治理 / top-30）本来就是 full 收录，
# 其标题不带「Cx · N 条」格式，也不应有本脚本的改写。
DOMAIN_FILES = {
    "代码审查.md", "语言与框架陷阱.md", "工具与运行时.md", "文档与演示文稿.md",
    "模型协作.md", "安全与逆向.md", "记忆与定时任务治理.md", "输出质量与验证.md",
    "数据与系统工程.md", "前端与设计.md", "工作流与协作.md",
}

LONGNOTE = re.compile(r"（\d+ 条原条目中选 \d+ 条[^）]*）")
BATCHLINE = re.compile(r"^收录批次：.*$\n?", re.M)
MODELINE = re.compile(r"^收录方式：.*$", re.M)
TITLE = re.compile(r"^(# .*?· )\d+( 条）)$", re.M)
CUTBLOCK = re.compile(r"## 剔除清单与理由(?![（]).*?(?=\n## |\Z)", re.S)
NUMBLOCK = re.compile(r"\n## 数字\n.*?(?=\n## |\Z)", re.S)


def main():
    write = "--write" in sys.argv
    for name in sorted(os.listdir(VAULT)):
        if not name.endswith(".md") or name not in DOMAIN_FILES:
            continue
        path = os.path.join(VAULT, name)
        txt = open(path, encoding="utf-8").read()
        orig = txt
        n = len(re.findall(r"^- \*\*", txt, re.M))
        if n == 0:
            continue

        txt = TITLE.sub(lambda m: m.group(1) + str(n) + m.group(2), txt)
        txt = MODELINE.sub("收录方式：全量收录 + 失效剔除（2026-12-13 修正口径）", txt)
        txt = BATCHLINE.sub("", txt)
        txt = LONGNOTE.sub("", txt)
        if "剔除清单与理由（复核后）" not in txt:
            txt = CUTBLOCK.sub(GUIDE, txt)
        txt = NUMBLOCK.sub("", txt)
        txt = re.sub(r"\n{3,}", "\n\n", txt).rstrip() + "\n"

        changed = txt != orig
        print("%-24s 条数 %3d  %s" % (name, n, "有改动" if changed else "无改动"))
        if changed and write:
            open(path, "w", encoding="utf-8", newline="\n").write(txt)
    print("\n%s" % ("已写入" if write else "预览模式，加 --write 写入"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
