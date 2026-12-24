#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""selfcheck.py — 仓库自证：结构 / 数字 / 台账 / 章程，四项都要能判真假

**本库原创。** 不来自任何来源仓。

配套 90-meta/AUTONOMY.md 第三节。设计原则来自 2026-12-13 的复核教训：
  「只判关键词出现」和「只数行数」是空检查；「自己自动改数据」是抹平证据。
  本脚本只读——发现数字不符只报告，不改文件。改写是人的动作，必须留痕。

用法：
  python tools/selfcheck.py        # 体检；退出码 0=全绿 1=有 FAIL
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 必需文件：含检查器自身与台账。删掉检查器 = 自证失效，必须被结构性拦下。
REQUIRED_FILES = [
    "README.md", "INDEX.md", "QUICKSTART.md", "CONTRIBUTING.md", "LICENSE.md",
    "90-meta/AUTONOMY.md",
    "90-meta/editorial-principles.md",
    "90-meta/sanitization.md",
    "90-meta/intake-log.md",
    "90-meta/validation-record-alias.md",   # 占位，不存在则不查（见下）
    "90-meta/deleted-files.txt",
    "tools/README.md",
    "tools/sanitize_check.py",
    "tools/link_check.py",
    "tools/deadref_check.py",
    "tools/selfcheck.py",
    "tools/run_all.py",
    "tools/intake.py",
    "tools/verify_remote.py",
]
OPTIONAL = {"90-meta/validation-record-alias.md"}

REQUIRED_DIRS = ["01-core", "10-skills", "20-experience", "30-tools",
                 "40-methods", "50-cases", "60-patterns", "70-external",
                 "90-meta", "tools", "_inbox"]

# 章程必须含的段落标题（判结构，不判关键词）
AUTONOMY_SECTIONS = [
    "绿区 · 直接做",
    "黄区 · 做完主动汇报",
    "红区 · 必须停下来问",
    "两层矩阵冲突时：取严",
    "修宪程序",
    "派不出、不采纳、反复出错",
    "自证义务",
    "失败与回滚",
]
RED_ZONE_MIN_ROWS = 9   # 红区至少 9 条动作

fails, warns = [], []


def F(m):
    fails.append(m)


def W(m):
    warns.append(m)


def rel(p):
    return os.path.relpath(p, ROOT).replace("\\", "/")


def walk(skip_git=True):
    out = []
    for base, dirs, files in os.walk(ROOT):
        if skip_git:
            # 技能库是外部收录内容（994 个第三方技能，带自己的 references/assets）。
            # 算进「本库有多少文件」会让这个数字失去意义（上万篇 md 里 99% 不是本库写的）。
            # 技能库自己的规模单列在 check_skill_lib()。
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", "技能库", "_variants")]
        for f in files:
            # 与 .gitignore 的 `_*.txt` / `_*.json` 保持一致：下划线开头的临时产物不入库，
            # 也不该被算进库体数字——否则「为了取证而写的文件」会改变被取证的数（实测 226→227）。
            if f.startswith("_") and f.endswith((".txt", ".json")):
                continue
            # 2026-12-16（应 R-16）：95-feedback/inbox/ 是外来审查报告的收件箱，不算库体数字——
            # 否则每来一份报告 selfcheck 就变红，只读审查者陷入「写报告就失败」的死锁。
            rel = os.path.relpath(os.path.join(base, f), ROOT).replace(os.sep, "/")
            # 2026-12-24：已处理/ 下的归档审查报告同样不算库体数字（inbox→已处理 搬家不改计数口径）
            if (rel.startswith("95-feedback/inbox/") or rel.startswith("95-feedback/已处理/")) and not rel.endswith("README.md"):
                continue
            out.append(os.path.join(base, f))
    return out


def all_files():
    return walk(True)


def all_md():
    return [p for p in all_files() if p.endswith(".md")]


def read(p):
    return open(p, encoding="utf-8", errors="replace").read()


# ---------- 1. 结构 ----------
def check_structure():
    print("\n=== 结构完整性 ===")
    for f in REQUIRED_FILES:
        if f in OPTIONAL:
            continue
        p = os.path.join(ROOT, f)
        if not os.path.isfile(p):
            F("缺必需文件: " + f)
        elif os.path.getsize(p) == 0:
            F("必需文件是空的: " + f)
    for d in REQUIRED_DIRS:
        if not os.path.isdir(os.path.join(ROOT, d)):
            F("缺顶层目录: " + d)
    print("  必需文件 %d / 顶层目录 %d" % (len(REQUIRED_FILES) - len(OPTIONAL), len(REQUIRED_DIRS)))


# ---------- 2. 空壳 ----------
def check_empty():
    print("\n=== 空壳文件 ===")
    bad = []
    for p in all_files():
        if os.path.splitext(p)[1] in (".md", ".py") and os.path.getsize(p) == 0:
            bad.append(rel(p))
    for b in bad:
        F("0 字节文件: " + b)
    if not bad:
        print("  无 0 字节 md/py")


# ---------- 3. 目录 README ----------
def check_skill_lib():
    """技能库规模单列——它是外部收录内容，不计入本库原创统计。"""
    print("\n=== 技能库规模（外部收录）===")
    lib = os.path.join(ROOT, "10-skills", "技能库")
    if not os.path.isdir(lib):
        print("  技能库不存在")
        return
    n_files = n_skills = n_dep = n_variants = 0
    total = 0
    for base, dirs, files in os.walk(lib):
        # 主份与变体分开算：只有主份才配 DEPENDENCIES.md
        is_variant = os.sep + "_variants" + os.sep in base + os.sep
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for f in files:
            n_files += 1
            if f == "SKILL.md":
                if not is_variant:
                    n_skills += 1
            elif f == "DEPENDENCIES.md":
                n_dep += 1
            try:
                total += os.path.getsize(os.path.join(base, f))
            except OSError:
                pass
    vdir = os.path.join(lib, "_variants")
    if os.path.isdir(vdir):
        n_variants = sum(1 for d in os.listdir(vdir) if os.path.isdir(os.path.join(vdir, d)))
    print(f"  {n_files} 文件 / {n_skills} 个主份 SKILL.md（含嵌套）/ {n_dep} 份 DEPENDENCIES / {n_variants} 个同名变体 / {total/1048576:.1f} MB")
    # 逐个目录核，不只看总数——总数相等掩盖不了「A 缺一份、B 多一份」
    deps_json = os.path.join(lib, "_deps.json")
    expect = None
    if os.path.exists(deps_json):
        try:
            import json as _json
            expect = _json.load(open(deps_json, encoding="utf-8"))
        except Exception:
            expect = None
    if expect:
        missing = [n for n in expect if not os.path.isfile(os.path.join(lib, n, "DEPENDENCIES.md"))]
        if missing:
            F(f"{len(missing)} 个技能目录缺 DEPENDENCIES.md（前 5 个：{missing[:5]}）——跑 python tools/gen_deps_md.py")
        elif n_dep != len(expect):
            # 多出来的（如变体目录误带）也报，但不阻断
            print(f"  注意：DEPENDENCIES 总数 {n_dep} ≠ 技能数 {len(expect)}，逐个核无缺失")
        else:
            print(f"  {len(expect)} 个技能目录逐个核过，都有 DEPENDENCIES.md")


def check_readme_per_dir():
    print("\n=== 目录 README ===")
    missing = [d for d in REQUIRED_DIRS
               if not os.path.isfile(os.path.join(ROOT, d, "README.md"))]
    for m in missing:
        F("顶层目录缺 README.md: " + m)
    if not missing:
        print("  %d 个顶层目录均有 README" % len(REQUIRED_DIRS))


# ---------- 4. 数字一致性（多处，不只一处） ----------
def check_numbers():
    print("\n=== 数字一致性（全库口径）===")
    real_files, real_md = len(all_files()), len(all_md())
    print("  实测: %d 文件 / %d md" % (real_files, real_md))

    targets = []

    p = os.path.join(ROOT, "INDEX.md")
    if os.path.isfile(p):
        txt = read(p)
        m = re.search(r"(\d+)\s*个文件（\s*(\d+)\s*份\s*md）", txt)
        if m:
            targets.append(("INDEX.md 开头声明", int(m.group(1)), int(m.group(2))))
        else:
            F("INDEX.md 找不到『N 个文件（M 份 md）』声明——数字无锚点")
        for mm in re.finditer(r"当前：\s*(\d+)\s*个\s*md", txt):
            targets.append(("INDEX.md 末尾『当前 N 个 md』", None, int(mm.group(1))))
        # 2026-12-24：末尾还有另一种写法「当前：N 个文件 / M 个 md」——之前没人验
        for mm in re.finditer(r"当前：\s*(\d+)\s*个文件\s*/\s*(\d+)\s*个?\s*md", txt):
            targets.append(("INDEX.md 末尾『当前 N 个文件 / M 个 md』", int(mm.group(1)), int(mm.group(2))))

    # 2026-12-15：QUICKSTART 也有一句「**N 个文件（M 份 md）**」——之前 sync_counts 改它、没人验
    p = os.path.join(ROOT, "QUICKSTART.md")
    if os.path.isfile(p):
        txt = read(p)
        m = re.search(r"\*\*(\d+)\s*个文件（\s*(\d+)\s*份\s*md）", txt)
        if m:
            targets.append(("QUICKSTART.md 文件/md 声明", int(m.group(1)), int(m.group(2))))
        else:
            F("QUICKSTART.md 找不到『**N 个文件（M 份 md）**』声明——数字无锚点")

    p = os.path.join(ROOT, "90-meta", "intake-log.md")
    if os.path.isfile(p):
        txt = read(p)
        # 只认带「当前实测」锤点的那一行；历史批次记录（「最终库内：130 个 md」）
        # 是当时的事实，不该被现在的数字覆盖。
        hits = list(re.finditer(r"当前实测[：:]\s*(\d+)\s*个\s*md", txt))
        if hits:
            targets.append(("intake-log.md 当前实测", None, int(hits[-1].group(1))))
        else:
            F("intake-log.md 没有「当前实测：N 个 md」抛点——台账无当前值")

    bad = 0
    for name, nf, nm in targets:
        if nf is not None and nf != real_files:
            F("%s 文件数 %d ≠ 实测 %d" % (name, nf, real_files))
            bad += 1
        if nm is not None and nm != real_md:
            F("%s md 数 %d ≠ 实测 %d" % (name, nm, real_md))
            bad += 1
    if not bad and targets:
        print("  %d 处数字声明全部与实测一致" % len(targets))
    print("  注：本脚本只报告，不自动改数字——改数字属黄区，必须人写理由")


# ---------- 5. 台账有效性 ----------
def check_intake():
    print("\n=== 收录台账 ===")
    p = os.path.join(ROOT, "90-meta", "intake-log.md")
    if not os.path.isfile(p):
        F("intake-log.md 缺失")
        return
    txt = read(p)
    rows = [l for l in txt.splitlines()
            if l.strip().startswith("|") and "---" not in l and len(l.strip()) > 8]
    print("  台账有效行: %d" % len(rows))
    if len(rows) < 5:
        F("台账只有 %d 行，少于 5 行——台账不可信" % len(rows))
    # 台账声称的检查器数量必须与 tools/ 实际 py 数一致
    # 只认「当前实测」那一行；历史批次里的「3 个检查器」是当时事实，不回改。
    m = re.search(r"当前实测[：:][^\n]*?(\d+)\s*个检查器", txt)
    if m:
        declared = int(m.group(1))
        real = len([f for f in os.listdir(os.path.join(ROOT, "tools"))
                    if f.endswith(".py") and f != "intake.py"])
        print("  台账称检查器 %d 个 / tools 实际 %d 个 py" % (declared, real))
        if declared != real:
            F("检查器数量不符：台账 %d，实际 %d" % (declared, real))
    else:
        F("intake-log 没有「当前实测…N 个检查器」声明")


# ---------- 6. 章程结构（判段落，不判关键词） ----------
def check_autonomy():
    print("\n=== 自治章程结构 ===")
    p = os.path.join(ROOT, "90-meta", "AUTONOMY.md")
    if not os.path.isfile(p):
        F("AUTONOMY.md 缺失——自治没有章程")
        return
    txt = read(p)
    miss = [s for s in AUTONOMY_SECTIONS if s not in txt]
    for s in miss:
        F("章程缺段: " + s)
    # 红区条目数
    red_start = txt.find("红区 · 必须停下来问")
    red_end = txt.find("两层矩阵冲突时", red_start) if red_start >= 0 else -1
    if red_start >= 0 and red_end > red_start:
        block = txt[red_start:red_end]
        rows = [l for l in block.splitlines()
                if l.strip().startswith("|") and "---" not in l
                and "动作" not in l and len(l.strip()) > 10]
        print("  红区条目: %d（要求 ≥%d）" % (len(rows), RED_ZONE_MIN_ROWS))
        if len(rows) < RED_ZONE_MIN_ROWS:
            F("红区只有 %d 条，少于 %d——红区被削过" % (len(rows), RED_ZONE_MIN_ROWS))
    else:
        F("定位不到红区段落，无法计数")
    if not miss:
        print("  %d 个必需段落齐备" % len(AUTONOMY_SECTIONS))


# ---------- 7. 检查器自身在不在区里 ----------
def check_governance_covers_tools():
    print("\n=== 检查器受管辖 ===")
    p = os.path.join(ROOT, "90-meta", "AUTONOMY.md")
    if not os.path.isfile(p):
        return
    txt = read(p)
    red_start = txt.find("红区 · 必须停下来问")
    red_end = txt.find("两层矩阵冲突时", red_start) if red_start >= 0 else -1
    if red_start < 0 or red_end <= red_start:
        F("定位不到红区块，无法判断检查器是否受管辖")
        return
    red = txt[red_start:red_end]
    need = ["检查脚本", "deleted-files.txt", "AUTONOMY.md"]
    miss = [n for n in need if n not in red]
    for m in miss:
        F("红区块里没有「%s」——检查器能改自己" % m)
    if not miss:
        print("  检查脚本 / deleted-files.txt / AUTONOMY.md 三项均在红区块内")


# ---------- 9. 生成物是否过期（动作索引） ----------
def check_generated_index():
    print("\n=== 生成物 ===")
    try:
        if os.path.join(ROOT, "tools") not in sys.path:
            sys.path.insert(0, os.path.join(ROOT, "tools"))
        import tripwire
        entries = tripwire.collect_entries()
        want = tripwire.gen_index(entries)
        cur = read(tripwire.OUT) if os.path.isfile(tripwire.OUT) else ""
        if cur != want:
            F("20-experience/动作索引.md 与 tools/tripwire.py 的生成结果不一致——重跑 python tools/tripwire.py")
        else:
            print("  动作索引与生成器一致（%d 条编号条目）" % len(entries))
    except Exception as e:  # 检查器自身坏了也要红
        F("动作索引检查失败：%r" % (e,))


# ---------- 10. 可读主集数字（脚本口径） ----------
def _reading_actual():
    if os.path.join(ROOT, "tools") not in sys.path:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
    import reading_ledger
    rows = reading_ledger.scan()
    readable = len(rows)
    lv = {1: 0, 2: 0, 3: 0}
    for _rel, _level in rows:
        if _level in lv:
            lv[_level] += 1
    variants = allmd = 0
    for dp, dn, fn in os.walk(ROOT):
        if ".git" in dp.split(os.sep):
            continue
        for f in fn:
            if f.endswith(".md"):
                allmd += 1
                if "_variants" in dp.split(os.sep):
                    variants += 1
    return readable, variants, allmd, lv


def check_reading_counts():
    print("\n=== 可读主集数字（脚本口径）===")
    readable, variants, allmd, lv = _reading_actual()
    print("  实测: 可读 %d / 变体 %d / 全库 md %d / L1 %d / L2 %d / L3 %d"
          % (readable, variants, allmd, lv[1], lv[2], lv[3]))
    claims = 0
    bad = 0
    for fn in ("00-START.md", "00-必修课.md", "INDEX.md", "README.md",
               "95-feedback/给审查agent的启动指令.md"):
        p = os.path.join(ROOT, fn)
        if not os.path.isfile(p):
            continue
        t = read(p)
        for pat, label, want in (
                (r"(\d[\d,]*)\s*篇可读\s*md", "可读主集", readable),
                (r"「读完\s*(\d[\d,]*)\s*篇」", "读完 N 篇", readable),
                (r"(\d[\d,]*)\s*是可读主集", "可读主集", readable),
                (r"(\d[\d,]*)\s*篇\s*md", "可读主集", readable),
                (r"_variants/`?\s*(?:的|里)?\s*(\d[\d,]*)", "变体数", variants),
                (r"另\s*(\d[\d,]*)\s*份\s*`_variants/`\s*副本", "变体数", variants),
                (r"实为\s*(\d[\d,]*)\s*篇", "全库 md", allmd),
                (r"含 inbox 审稿）\s*(\d[\d,]*)\s*篇", "全库 md", allmd),
                # 2026-12-24 晚补：L1/L2/L3 分级数 + 「N 篇 md」写法 —— SECURITY.md 入账后
                # 10258→10259 只在 4 个文件里同步过，分级数与 95-feedback 那句漏了
                (r"L1 必读\s*(\d[\d,]*)", "L1", lv[1]),
                (r"L2 技能正文\s*(\d[\d,]*)", "L2", lv[2]),
                (r"L3 参考资料\s*(\d[\d,]*)", "L3", lv[3]),
                (r"\|\s*\*\*L1\*\*\s*\|\s*(\d[\d,]*)", "L1 表", lv[1]),
                (r"\|\s*\*\*L2\*\*\s*\|\s*(\d[\d,]*)", "L2 表", lv[2]),
                (r"\|\s*\*\*L3\*\*\s*\|\s*(\d[\d,]*)", "L3 表", lv[3])):
            for m in re.finditer(pat, t):
                claims += 1
                if int(m.group(1).replace(",", "")) != want:
                    F("%s %s %s ≠ 实测 %d" % (fn, label, m.group(1), want))
                    bad += 1
    if claims and not bad:
        print("  %d 处可读主集数字与实测一致" % claims)
    if not claims:
        F("没找到任何可读主集数字声明——数字无锚点")


def check_review_ledger():
    print("\n=== 复核落盘（AUTONOMY §4）===")
    p = os.path.join(ROOT, "90-meta", "验证记录.md")
    if not os.path.isfile(p):
        F("验证记录.md 缺失——复核结论无处落盘")
        return
    txt = read(p)
    m = re.search(r"^## 复核登记表.*?$(.*?)(?=^## |\Z)", txt, re.M | re.S)
    if not m:
        F("验证记录.md 缺「复核登记表」段——复核结论没有机读落盘")
        return
    block = m.group(1)
    rows = [l.strip() for l in block.splitlines() if l.strip().startswith("|")]
    data = [r for r in rows if "---" not in r and "日期" not in r.split("|")[1]]
    if len(data) < 10:
        F("复核登记表只有 %d 行——表格不可信" % len(data))
    seen = set()
    for r in data:
        cells = [c.strip() for c in r.strip("|").split("|")]
        if len(cells) < 5:
            F("复核登记表行列数不足: %s" % r[:60])
            continue
        d, thread, kind, verdict, adopt = cells[0], cells[1], cells[2], cells[3], cells[4]
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", d):
            F("复核登记表日期不合法: %s" % d)
        tid = thread.strip("` ")
        if not re.match(r"^subagent-\d+-[a-z0-9]+$", tid):
            F("复核登记表 thread 不合法: %s" % thread)
        elif tid in seen:
            F("复核登记表 thread 重复: %s" % tid)
        seen.add(tid)
        if verdict not in ("采纳", "部分采纳", "不采纳"):
            F("复核登记表 verdict 不合法: %s（%s）" % (verdict, tid))
        if not adopt or adopt == "-":
            F("复核登记表「采纳」为空: %s" % tid)
    allids = set(re.findall(r"subagent-\d+-[a-z0-9]+", txt))
    missing = sorted(allids - seen)
    for t in missing:
        F("thread %s 在验证记录里出现但没登记进复核登记表" % t)
    print("  复核登记 %d 条 / 验证记录里的 thread %d 个" % (len(seen), len(allids)))
    if not missing and data:
        print("  全部 thread 已落盘（thread + verdict + 采纳）")


def main():
    print("selfcheck · %s" % ROOT)
    from collections import Counter
    checks = [check_structure, check_empty, check_readme_per_dir, check_numbers,
              check_skill_lib, check_intake, check_autonomy, check_governance_covers_tools,
              check_generated_index, check_reading_counts, check_review_ledger]
    for c in checks:
        c()

    print("\n=== 结果 ===")
    for w in warns:
        print("  WARN " + w)
    for f in fails:
        print("  FAIL " + f)
    if not fails:
        print("  PASS %d 项检查通过，%d 条提示" % (len(checks), len(warns)))
        return 0
    print("  %d 项不通过" % len(fails))
    return 1


if __name__ == "__main__":
    sys.exit(main())
