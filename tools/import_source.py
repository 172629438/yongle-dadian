# -*- coding: utf-8 -*-
"""import_source.py — 把源库未收录条目全量导入库文件（脱敏 + 保留源编号）

**本文件为原创。**

## 定位修正（2026-12-13）
首版收录口径是「只收跨环境可迁移的抽象原则」，剔除理由大量是「换环境即失效」。
这个前提是错的：本库的读者是**同机部署的新 agent**，环境就是 Windows + PowerShell 5.1 + Hana。
所以口径改为：**全量导入，只剔「对象已明确失效」与「纯状态记录」**。
具体操作细节恰恰是新 agent 最需要的——抽象原则它自己会推，踩坑点推不出来。

## 用法
    python tools/import_source.py C3            # 预览将导入的条数与前 5 条
    python tools/import_source.py C3 --write    # 实际写入库文件

## 保证
- 只导入 `90-meta/provenance-map.tsv` 中**未命中**的源编号，已收的不重复导入
- 保留源编号（C3-0021），日后可回源核对
- 路径符号化；项目名保留（个人库优先可用性，公开前统一二次脱敏）
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.path.join(ROOT, "20-experience")
META = os.path.join(ROOT, "90-meta")
# 源仓本地路径。**2026-12-13 修：去掉硬编码的 GitHub 账号名**（原来默认路径带 `<owner>__` 前缀），
# 改为同 `intake.py` 一样从 `YD_REPOS_DIR` 取。
_REPOS_DIR = os.environ.get("YD_REPOS_DIR", "")
COMPANY = os.environ.get("HANA_COMPANY_EXP") or (
    os.path.join(_REPOS_DIR, "Hana-company", "30-experience") if _REPOS_DIR else "")

PAIRS = {
    "C1": ("C1-代码审查与修复.md", "代码审查.md", "代码审查"),
    "C2": ("C2-语言与框架陷阱.md", "语言与框架陷阱.md", "语言与框架陷阱"),
    "C3": ("C3-工具与运行时.md", "工具与运行时.md", "工具与运行时"),
    "C5": ("C5-文档与演示.md", "文档与演示文稿.md", "文档与演示文稿"),
    "C7": ("C7-模型协作.md", "模型协作.md", "模型协作"),
    "C8": ("C8-安全与逆向.md", "安全与逆向.md", "安全与逆向"),
    "C10": ("C10-记忆与任务治理.md", "记忆与定时任务治理.md", "记忆与定时任务治理"),
    "C11": ("C11-输出质量与验证.md", "输出质量与验证.md", "输出质量与验证"),
    "C12": ("C12-数据与系统工程.md", "数据与系统工程.md", "数据与系统工程"),
    "C13": ("C13-前端与设计.md", "前端与设计.md", "前端与设计"),
    "C15": ("C15-工作流与协作.md", "工作流与协作.md", "工作流与协作"),
}

# 路径符号化（顺序敏感：先长后短）
# 符号取本库既定四件套（见 01-core/路径符号化方法.md）：
#   %AGENT_HOME% / %WORKBENCH% / %PROJ:<名>% / %DATA:<类>%
# 注意不是 %HANAKO%——`sanitize_check.py` 把它列为「未替换的旧命名空间」。
REPLACE = [
    (re.compile(r"[A-Za-z]:\\Users\\LENOVO\\\.hanako", re.I), "%AGENT_HOME%"),
    (re.compile(r"[A-Za-z]:\\Users\\LENOVO(?![\\\w])", re.I), "%HOME%"),
    (re.compile(r"[A-Za-z]:\\Users\\Administrator(?![\\\w])", re.I), "%HOME%"),
    (re.compile(r"[A-Za-z]:\\DS ?work", re.I), "%WORKBENCH%"),
]

# 明确失效标记：命中即跳过，不导入
DEAD = re.compile(r"【失效[^】]*】|已退役|已删除·|【对象已退役")

C_ITEM = re.compile(r"\[([A-Z]\d+-\d+)\]\s*(.+)$")

SECTION_TITLE = "## 全量补录（源库未收条目 · 2026-12-13）"
SECTION_NOTE = (
    "> 口径修正：首版以「换环境即失效」为由剔除了大量具体操作细节。\n"
    "> 本库读者是同机部署的新 agent，环境不变，故改为**全量收录、只剔失效**。\n"
    "> 条目保留源编号，可回源核对；路径已符号化，项目名保留（公开前统一二次脱敏）。\n"
)


def clean(s):
    for pat, rep in REPLACE:
        s = pat.sub(rep, s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def read_src(path):
    """返回 [(编号, 正文)]。

    切分依据两个锚点：
      1. `[Cx-nnnn]` 条目开头
      2. `## ` 分节标题——源文件里有「## 来源：xxx（n 条）」这类分隔，
         不切会把标题和其后内容并入上一条（已实测踩到：一条里混了三件事）
    """
    if not os.path.isfile(path):
        return []
    raw = open(path, encoding="utf-8", errors="replace").read()
    blocks = re.split(r"(?=\[[A-Z]\d+-\d+\]|^## )", raw, flags=re.M)
    out = []
    for b in blocks:
        b = b.strip()
        if not b.startswith("["):
            continue
        m = C_ITEM.search(b.split("\n")[0] + " " + " ".join(b.split("\n")[1:]))
        if not m:
            continue
        body = re.sub(r"^\s*\d+\.\s*", "", b)
        body = re.sub(r"^\[[A-Z]\d+-\d+\]\s*", "", body)
        body = re.sub(r"^>\s*", "", body)
        body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
        body = clean(body)
        body = re.sub(r"\s+\d+\.\s*$", "", body).strip()
        if len(body) > 8:
            out.append((m.group(1), body))
    return out


def read_hit(domain):
    """已命中的源编号（provenance-map.tsv 只在命中时写行）"""
    hit = set()
    pf = os.path.join(META, "provenance-map.tsv")
    if not os.path.isfile(pf):
        return hit
    for line in open(pf, encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if len(f) >= 2 and f[0] == domain:
            hit.add(f[1])
    return hit


def main():
    if len(sys.argv) < 2 or sys.argv[1].upper() not in PAIRS:
        print("用法：python tools/import_source.py <%s> [--write]" % "|".join(PAIRS))
        return 2
    dom = sys.argv[1].upper()
    write = "--write" in sys.argv
    sname, vname, label = PAIRS[dom]

    src = read_src(os.path.join(COMPANY, sname))
    if not src:
        # 2026-12-15：源读不到时绝不能 --write（会把已有补录节截成空壳）
        print("%s：源目录不可读或为空（COMPANY 环境变量/路径对吗？），不写盘。" % dom)
        return 2
    hit = read_hit(dom)
    todo = [(sid, txt) for sid, txt in src if sid not in hit]
    dead = [(sid, txt) for sid, txt in todo if DEAD.search(txt)]
    live = [(sid, txt) for sid, txt in todo if not DEAD.search(txt)]

    print("%s：源 %d 条，已命中 %d 条，待导入 %d 条（其中失效 %d 条跳过）"
          % (dom, len(src), len(hit), len(live), len(dead)))
    for sid, txt in live[:5]:
        print("    %s  %s…" % (sid, txt[:48]))
    if len(live) > 5:
        print("    …… 另 %d 条" % (len(live) - 5))
    if dead:
        print("  跳过（已失效）：" + "、".join(s for s, _ in dead))

    if not write:
        print("\n预览模式。加 --write 写入 %s" % vname)
        return 0

    vpath = os.path.join(VAULT, vname)
    body = open(vpath, encoding="utf-8").read() if os.path.isfile(vpath) else ""
    # 幂等：已存在补录节则先截掉旧的
    cut = body.find("\n" + SECTION_TITLE)
    if cut > 0:
        body = body[:cut].rstrip() + "\n"
    lines = [body.rstrip(), "", "---", "", SECTION_TITLE, "", SECTION_NOTE, ""]
    for sid, txt in live:
        lines.append("- **%s**：%s" % (sid, txt))
    lines.append("")
    open(vpath, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("\n已写入 %s：%d 条" % (vname, len(live)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
