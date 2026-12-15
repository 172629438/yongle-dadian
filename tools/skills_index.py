# -*- coding: utf-8 -*-
"""生成技能总表 —— 994 个技能一览（名字 / 一句话 / 依赖等级）。

来源：本文件为原创 · 2026-12-14。

为什么不自动分类：按关键词猜分类的准确率大约七成，错的那些会让人找不到技能。
所以这一版只做「平铺 + 依赖等级 + 一句话」，让读者用编辑器的搜索找。
分类留给人工挑选的「精华 30」放在 README。

用法：python tools/skills_index.py
"""
import json
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ROOT = os.path.join(REPO, "10-skills", "技能库")
OUT = os.path.join(REPO, "10-skills", "技能总表.md")
DEPS = os.path.join(ROOT, "_deps.json")

LEVEL_LABEL = {
    "zero": "零依赖",
    "python": "Python",
    "node": "Node",
    "system": "系统工具",
    "hardware": "硬件",
    "credentials": "凭据",
}


def read_front(text):
    """从 SKILL.md 的 frontmatter 里取 name / description。"""
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    block = m.group(1) if m else text[:800]
    name, desc = "", ""
    for line in block.split("\n"):
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip().strip("\"'")
        elif line.startswith("description:"):
            desc = line.split(":", 1)[1].strip().strip("\"'")
    if not desc:
        # 退一步：取正文第一个非空非标题行
        for line in text.split("\n"):
            s = line.strip()
            if s and not s.startswith(("#", "---", ">")):
                desc = s
                break
    return name, desc


def main():
    deps = json.load(open(DEPS, encoding="utf-8"))
    rows = []
    for name in sorted(deps.keys()):
        d = os.path.join(ROOT, name)
        p = os.path.join(d, "SKILL.md")
        if not os.path.exists(p):
            continue
        text = open(p, encoding="utf-8", errors="replace").read()
        _, desc = read_front(text)
        desc = re.sub(r"\s+", " ", desc).strip()
        if len(desc) > 90:
            desc = desc[:88] + "…"
        lvl = LEVEL_LABEL.get(deps[name]["level"], deps[name]["level"])
        rows.append((name, desc, lvl))

    from collections import Counter
    c = Counter(r[2] for r in rows)

    lines = [
        f"<!-- 本文件为生成物 · {date.today().isoformat()}。由 tools/skills_index.py 从各技能 SKILL.md 的 frontmatter 生成，不手改。 -->",
        "",
        f"# 技能总表 · {len(rows)} 个",
        "",
        f"> 生成时间：{date.today().isoformat()} · 全部 {len(rows)} 个技能 · 一句话取自各 SKILL.md 的 description",
        ">",
        "> **怎么用这张表**：不要通读。用编辑器的搜索（Ctrl+F）搜你关心的词——「PDF」「鸿蒙」「渗透」「储能」都能搜到。",
        "> 找到名字后，进那个目录读 `SKILL.md`；要装什么看同目录的 `DEPENDENCIES.md`。",
        "",
        "## 依赖分布",
        "",
        "| 等级 | 数量 | 说明 |",
        "|---|---:|---|",
    ]
    order = ["零依赖", "Python", "系统工具", "凭据", "Node", "硬件"]
    note = {
        "零依赖": "装了 Markdown 阅读器就能用，不用装任何东西",
        "Python": "要 `pip install` 一个或多个包",
        "系统工具": "要装外部命令（ffmpeg / pandoc / adb 这类）",
        "凭据": "要申请 API key",
        "Node": "要 `npm i` 包",
        "硬件": "要特定硬件（NVIDIA 显卡 / 大显存）",
    }
    for k in order:
        lines.append(f"| {k} | {c.get(k, 0)} | {note[k]} |")
    lines += ["", "全局部署方法见 `依赖与环境.md`。", "", "---", "",
              "## 全部技能", "",
              "| 技能 | 一句话 | 依赖 |", "|---|---|---|"]
    for name, desc, lvl in rows:
        lines.append(f"| **{name}** | {desc} | {lvl} |")

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"写出 {len(rows)} 行 → {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
