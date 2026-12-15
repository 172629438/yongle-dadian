#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tripwire.py · 动作索引生成器（tripwire index）

**本库原创。** 不来自任何来源仓。

要解决的问题（诊断报告 P0-3）：454 条经验按「域」组织，读者工作时脑子里是「动作」。
两个维度对不上，等于没有索引——弱模型根本不会想起该查哪条。

本脚本按「你正在做什么动作」重建入口，不重排原文：
  输入：一个动作词（如 `替换`）
  输出：这个动作下所有踩过的坑

生成物 `20-experience/动作索引.md` 由本脚本产出，**不许手改**。
按 M05 教训：索引必须随身带生成器，否则生成器一丢，索引变死档。

2026-12-13 首版实测两处修正（已写入代码，不是注释提醒）：
  1. 触发词不能用单字——「改」「写」「配置」把一个组的命中拉到 45 条且混进无关条目。
  2. 条目正则会漏掉 `**E06-0009 / E06-0147**` 这种双编号写法，454 条只提到 435 条。

用法：
  python tools/tripwire.py                      # 生成 20-experience/动作索引.md
  python tools/tripwire.py 替换                  # 查：做替换时会踩什么坑
  python tools/tripwire.py --list               # 列出所有动作组
  python tools/tripwire.py --check              # 只检查生成物是否过期（CI 用）
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP_DIR = os.path.join(ROOT, "20-experience")
OUT = os.path.join(EXP_DIR, "动作索引.md")

# 支持单编号、双编号（A / B）、带证据等级前缀的写法。
# 2026-12-13 修：原正则只认 `E\d{2}-\d{4}` 与 `[MRAI]短编号`，
# 漏掉了全量补录的 `C1-0088` / `C3-0040` / `C11-0049` 这种 `C数字-四位` 格式——
# 而全量补录正是最新、最具体的那一批（实测：C 系列一条都没进索引）。
# 2026-12-16 修：续号可以只写裸数字（`C9-0120 / 0121`、`C9-0052 / 0053 / 0054`），
# 之前只认带前缀的续号，5 个条目块（13 个编号）进不了索引。
ENTRY_RE = re.compile(
    r"^\s*(?:[-*]\s+)?\*\*\s*"
    r"([EC]\d{1,2}-\d{4}|[MRAI]\d{1,3}(?:/[A-Z]\d+)*)"
    r"(?:\s*/\s*(?:[EC]\d{1,2}-\d{4}|[MRAI]\d{1,3}(?:/[A-Z]\d+)*|\d{4}|\d{1,3}))*"
    r"\s*\*\*"
)

# 动作组定义：组名 → (触发词, 说明)
# 触发词必须有**强特征**，不能用单字——2026-12-13 首版用「改/写/配置」把半个库拉进同一组，实测已证误分。
# 一组可以命中多条，允许重叠（一条经验本来就可能治几个动作）。
GROUPS = [
    ("替换与改写文本", ["str.replace", "replace(", "批量替换", "批量改写", "全局替换", "文本替换",
                  "正则替换", "字符串替换", "编辑是叠加式", "count == expected"],
     "动到已存在文本的任何操作：改代码片段、批量重命名、更新文档段落"),
    ("写文件与改配置", ["写文件", "写入磁盘", "落盘", "frontmatter", "配置文件", "write(",
                  "覆盖写入", "编码写回", "BOM"],
     "创建或覆盖持久内容：新文件、改配置、写生成物"),
    ("跑脚本与命令", ["退出码", "exit code", "stdout", "管道", "shell 路由", "首 token",
                  "打头", "cmd.exe", "PATH", "命令行", "编码错误", "乱码", "grep ", "编码解"],
     "执行外部程序：shell、Python 脚本、CLI 工具"),
    ("审查别人的东西", ["审查", "复核", "审计", "subagent", "子代理", "对抗性审"],
     "看别人的产出并下判断：代码审查、文档审阅、资产审计"),
    ("交付与声明完成", ["完成声明", "交付", "验收", "已修复", "已落地", "宣布完成", "声称"],
     "向人宣布结果：说做完了、交成品、写总结"),
    ("数据处理与数字", ["合计", "汇总", "口径", "统计", "count 冒充", "sum(", "占比", "虚高"],
     "算数：汇总、占比、对比、单位换算、口径对齐"),
    ("视觉与排版", ["排版", "版式", "渲染", "字体", "越界", "截图", "像素", "对比度", "画布"],
     "要给人看的东西：PPT、文档版式、网页、图表"),
    ("抓取与外部资料", ["抓取", "爬取", "防盗链", "HTTP 200", "下载", "来源", "搜索结果"],
     "从外部拿数据：爬虫、API、搜索、读别人给的文档"),
    ("记忆与索引治理", ["索引", "台账", "经验库", "技能库", "记忆写入", "重建", "过时标注"],
     "维护自己的知识资产：写记忆、建索引、改台账"),
    ("测试与验证", ["测试", "assert", "阴性对照", "阳性对照", "复算", "双算", "对照组", "旧实现上跑红"],
     "证明结果对：写测试、做对照、换路径验"),
]

# 每组最多列几条。索引的价值在准不在全：45 条摆给弱模型，等于没给。
MAX_PER_GROUP = 15

# 致命度词：命中越多越靠前。弱模型最需要的是一错就毁交付的那类。
FATAL = ["静默", "伪装", "假绿", "不报错", "覆盖", "丢失", "损坏", "错报", "假通过", "虚高", "永远不"]


def read(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()


def collect_entries():
    """返回 [(编号, 首句, 全块, 文件名)]"""
    out = []
    if not os.path.isdir(EXP_DIR):
        return out
    for fn in sorted(os.listdir(EXP_DIR)):
        if not fn.endswith(".md") or fn == "动作索引.md":
            continue
        p = os.path.join(EXP_DIR, fn)
        try:
            text = read(p)
        except Exception:
            continue
        lines = text.splitlines()
        starts = [i for i, ln in enumerate(lines) if ENTRY_RE.match(ln)]
        heads = [i for i, ln in enumerate(lines) if re.match(r"^#{1,6}\s", ln)]
        for idx, s in enumerate(starts):
            # 块尾 = min(下一个条目, 下一个标题, s+25 行)。
            # 不按标题截断，会让「未被编号正则识别的条目」被前一条吞掉，
            # 把别的动作的关键词算进来（实测：E07-0006 因吞了后文而被归进「替换」组）。
            cands = [s + 25]
            if idx + 1 < len(starts):
                cands.append(starts[idx + 1])
            nxt_head = next((h for h in heads if h > s), None)
            if nxt_head is not None:
                cands.append(nxt_head)
            e = min(cands)
            block = "\n".join(lines[s:e]).strip()
            if len(block) < 20:
                continue
            m = ENTRY_RE.match(lines[s])
            num = m.group(1) if m else "?"
            body = re.sub(r"^\s*(?:[-*]\s+)?\*\*[^*]+\*\*\s*", "", lines[s]).strip()
            # 取到第一个句末标点，不硬截断——截断会把「判据」那半句切掉
            first = re.split(r"(?<=[。；;])", body)[0].strip()
            if len(first) > 110:
                first = first[:110] + "…"
            out.append((num, first, block, fn))
    return out


def match_groups(block):
    low = block.lower()
    return [name for name, kws, _ in GROUPS if any(k.lower() in low for k in kws)]


def gen_index(entries):
    by_group = {name: [] for name, _, _ in GROUPS}
    ungrouped = []
    for num, first, block, fn in entries:
        hits = match_groups(block)
        fatal = sum(1 for w in FATAL if w in block)
        if not hits:
            ungrouped.append((num, first, fn, fatal))
        for h in hits:
            by_group[h].append((num, first, fn, fatal))

    lines = [
        "<!-- 本文件由 tools/tripwire.py 生成，**不许手改**。改判据或关键词请改脚本后重跑。 -->",
        "",
        "# 动作索引 · 你正在做什么 → 这个动作踩过什么坑",
        "",
        "**本库原创（生成物）。** 不来自任何来源仓；内容是经验库各条目的摘录重组。",
        "",
        f"> **为什么有这一页**：{len(entries)} 条经验按「域」组织，但你干活时脑子里是「动作」。",
        "> 两个维度对不上，就等于没有索引——你不会在工作到一半时想起「代码审查那个文件里好像有一条」。",
        f"> **用法**：干活前扫一眼你那个动作组。每组只列前 {MAX_PER_GROUP} 条（按致命度排序），",
        "> 超出部分只报数。查具体条目：`python tools/tripwire.py 关键词`。",
        "",
        "---",
        "",
    ]

    for name, kws, desc in GROUPS:
        items = sorted(by_group[name], key=lambda x: -x[3])
        lines.append(f"## {name} · {len(items)} 条（列前 {min(len(items), MAX_PER_GROUP)}）")
        lines.append("")
        lines.append(f"> {desc}")
        lines.append("")
        if not items:
            lines.append("（本组暂无条目）")
            lines.append("")
            continue
        lines.append("| 编号 | 这一条盯的是什么 | 出处 |")
        lines.append("|---|---|---|")
        for num, first, fn, _f in items[:MAX_PER_GROUP]:
            safe = first.replace("|", "／").replace("\n", " ")
            lines.append(f"| `{num}` | {safe} | {fn} |")
        if len(items) > MAX_PER_GROUP:
            lines.append(f"| … | 另有 {len(items) - MAX_PER_GROUP} 条未列 | 用 `tripwire.py 关键词` 查 |")
        lines.append("")
        # 全编号清单：不膨胀，但让读者知道本组到底有哪些条（截断只影响展开，不影响可见性）
        if len(items) > MAX_PER_GROUP:
            nums = " · ".join(f"`{n}`" for n, _f, _fn, _fa in items)
            lines.append(f"<sub>本组全部 {len(items)} 条：{nums}</sub>")
            lines.append("")

    ungrouped_sorted = sorted(ungrouped, key=lambda x: -x[3])
    lines.append("---")
    lines.append("")
    lines.append(f"## 未归组 · {len(ungrouped)} 条（列前 {min(len(ungrouped), 30)}）")
    lines.append("")
    lines.append("> 关键词没命中任何动作组。大多是纯判断类经验（关于人、沟通、方向），不属于某个具体动作。")
    lines.append("> **未归组不等于没用**——它们是「什么时候该停」那一类。")
    lines.append("")
    if ungrouped_sorted:
        lines.append("| 编号 | 一句话 | 出处 |")
        lines.append("|---|---|---|")
        for num, first, fn, _f in ungrouped_sorted[:30]:
            safe = first.replace("|", "／").replace("\n", " ")
            lines.append(f"| `{num}` | {safe} | {fn} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 口径声明")
    lines.append("")
    lines.append("1. **归组靠关键词命中正文**，会误分也会漏分。发现归错：改 `tools/tripwire.py` 的 `GROUPS` 后重跑，不要手改本文件。")
    lines.append("2. **一条经验可以属于多个动作组**——它本来就治几个动作。")
    lines.append(f"3. 本次收录：{len(entries)} 条编号条目，归组 {sum(len(v) for v in by_group.values())} 次，未归组 {len(ungrouped)} 条。")
    lines.append(f"4. **每组只列前 {MAX_PER_GROUP} 条**（按致命词命中数排序），其余不列——索引的价值在准，不在全。")
    lines.append("5. 排序只是提示，不是「重要性排名」：全列出来的那几条同样可能是致命的。")
    lines.append("")
    return "\n".join(lines) + "\n"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    entries = collect_entries()

    if "--list" in sys.argv:
        for name, kws, _ in GROUPS:
            print(f"{name}  （触发词：{' / '.join(kws[:4])}…）")
        return 0

    if "--check" in sys.argv:
        if not os.path.exists(OUT):
            print("FAIL 动作索引不存在，先跑 python tools/tripwire.py")
            return 1
        if read(OUT) != gen_index(entries):
            print("FAIL 动作索引已过期（原文或脚本变了），重跑 python tools/tripwire.py")
            return 1
        print("OK 动作索引与生成器一致")
        return 0

    if args:
        kw = args[0]
        hits = [(n, f, fn) for n, f, b, fn in entries if kw.lower() in b.lower()]
        print(f"关键词「{kw}」命中 {len(hits)} 条：")
        for n, f, fn in hits[:40]:
            print(f"  {n}  {f}   [{fn}]")
        return 0

    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(gen_index(entries))
    print(f"已生成 {os.path.relpath(OUT, ROOT)}：{len(entries)} 条编号条目")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
