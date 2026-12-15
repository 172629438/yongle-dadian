# -*- coding: utf-8 -*-
"""build_provenance.py — 把库内条目反向映射回源编号，算出真漏清单

**本文件为原创。**

## 为什么需要它
现有 20-experience 的条目被摘要改写过，措辞与源库不同，编号也是自编的（E06-xxx）。
因此「收了没有」无法靠编号或字符串比对回答。不清这一步，补收就是盲补。

## 做法
同域一对一比对（源 C1 ↔ 库 代码审查.md …）。用 2-gram **重叠系数**做模糊匹配：
- 中文按字切 2-gram，去标点空白
- 相似度 = |交集| / min(|源|, |库|)   ← 不用 Jaccard
- 阈值 0.55 判同源

## 为什么不用 Jaccard
Jaccard 除以并集，对长度不对称惩罚过重：源 200 字（199 个 bigram）vs 库改写后 80 字（79 个），
即使短条目被长条目**完全覆盖**，Jaccard 也只有 79/199≈0.40，会被误判成「没收」。
重叠系数除以较短边，完全覆盖时得 1.0，符合「库内条目是否源于该源条目」这个判断方向。
（2026-12-13 首版用 Jaccard 得出收录率 26%，是算法假象；改用重叠系数后重算。）

## 输出
1. `90-meta/provenance-map.tsv`：源编号 → 库内编号 → 相似度（人工复核用）
2. `90-meta/missing-<域>.md`：未匹配的源条目原文（补收清单）
3. 控制台汇总：每域 源数 / 库数 / 命中数 / 真漏数

用法：
    python tools/build_provenance.py            # 全量
    python tools/build_provenance.py C3         # 只跑某域
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.path.join(ROOT, "20-experience")
META = os.path.join(ROOT, "90-meta")
# 源仓本地路径。**2026-12-13 修：原来默认路径里硬编码了 GitHub 账号名**（`<owner>__Hana-company`），
# 而 `sanitize_check.py` 把本文件列在 SKIP_FILES 里（因为它含源库路径与正则）——
# **豁免造成的直接后果：账号名就在库里躺了很久没人发现。**
# 现改为同 `intake.py` 一样从 `YD_REPOS_DIR` 取，默认值不含任何账号。
_REPOS_DIR = os.environ.get("YD_REPOS_DIR", "")
COMPANY = os.environ.get("HANA_COMPANY_EXP") or (
    os.path.join(_REPOS_DIR, "Hana-company", "30-experience") if _REPOS_DIR else "")

# (源文件, 库内文件, 域号)
PAIRS = [
    ("C1-代码审查与修复.md", "代码审查.md", "C1"),
    ("C2-语言与框架陷阱.md", "语言与框架陷阱.md", "C2"),
    ("C3-工具与运行时.md", "工具与运行时.md", "C3"),
    ("C5-文档与演示.md", "文档与演示文稿.md", "C5"),
    ("C7-模型协作.md", "模型协作.md", "C7"),
    ("C8-安全与逆向.md", "安全与逆向.md", "C8"),
    ("C10-记忆与任务治理.md", "记忆与定时任务治理.md", "C10"),
    ("C11-输出质量与验证.md", "输出质量与验证.md", "C11"),
    ("C12-数据与系统工程.md", "数据与系统工程.md", "C12"),
    ("C13-前端与设计.md", "前端与设计.md", "C13"),
    ("C15-工作流与协作.md", "工作流与协作.md", "C15"),
]

C_ITEM = re.compile(r"\[([A-Z]\d+-\d+)\]\s*(.+)$")
V_ITEM = re.compile(r"\*\*([A-Z0-9][\w\-]*)\*\*[^：:]*[：:]\s*(.+)$")

THRESH = 0.55          # 判同源（重叠系数口径）
STRIP = re.compile(r"[*`_\[\]【】（）()，。；：、！？\s>#\"'·—…“”‘’《》<>~|]")
DROP = re.compile(r"<!--.*?-->|^【[^】]*】|^\d{4}-\d{2}-\d{2}[^\s]*\s*")


def bigrams(s):
    s = DROP.sub("", s)
    s = STRIP.sub("", s)
    if len(s) < 2:
        return {s} if s else set()
    return {s[i:i + 2] for i in range(len(s) - 1)}


def overlap(a, b):
    """重叠系数：交集 / 较短边。完全覆盖得 1.0"""
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def read_src(path):
    """返回 [(编号, 正文)]；条目可能跨行，按 [Cx-nnnn] 切块"""
    if not os.path.isfile(path):
        return []
    raw = open(path, encoding="utf-8", errors="replace").read()
    # 两个切分锚点：[Cx-nnnn] 条目开头，以及「## 」分节标题
    # （后者用于「## 来源：xxx」这类分隔，不切会被并入上一条）
    blocks = re.split(r"(?=\[[A-Z]\d+-\d+\]|^## )", raw, flags=re.M)
    out = []
    for b in blocks:
        b = b.strip()
        if not b.startswith("["):
            continue
        m = C_ITEM.search(b.split("\n")[0] + " " + " ".join(b.split("\n")[1:]))
        if not m:
            continue
        body = re.sub(r"^\s*\d+\.\s*", "", b.strip())
        body = re.sub(r"^\[[A-Z]\d+-\d+\]\s*", "", body)
        body = re.sub(r"^>\s*", "", body)
        body = " ".join(body.split())
        # 去掉 split 残留的尾部序号（"... 3."）
        body = re.sub(r"\s+\d+\.\s*$", "", body).strip()
        if body:
            out.append((m.group(1), body))
    return out


def read_vault(path):
    """库内条目解析。

    不能只靠单编号正则：库内真实写法有三种——
      - **E06-0009 / E06-0147**：正文        （双编号合并）
      - **E06-0022** `[D1]`：正文            （带证据等级标记）
      - **零散-01**：正文
    所以判据是「行以 `- **` 开头」，id 取首个 **...** 内容，正文取剩余部分去标记。
    （2026-12-13 修正：首版用单编号正则，库数漏计→已收条目被判成真漏。）
    """
    out = []
    if not os.path.isfile(path):
        return out
    for line in open(path, encoding="utf-8", errors="replace"):
        s = line.strip()
        if not s.startswith("- **"):
            continue
        m = re.match(r"-\s*\*\*([^*]+)\*\*", s)
        if not m:
            continue
        vid = m.group(1).strip()
        body = s[m.end():]
        body = re.sub(r"^\s*`?\[[^\]]*\]`?\s*", "", body)   # 去 [D1] / [来源] 标记
        body = re.sub(r"^[：:]\s*", "", body)
        body = " ".join(body.split())
        if body:
            out.append((vid, body))
    return out


def main():
    only = sys.argv[1].upper() if len(sys.argv) > 1 else None
    os.makedirs(META, exist_ok=True)
    prov, summary = [], []
    for sname, vname, dom in PAIRS:
        if only and dom != only:
            continue
        src = read_src(os.path.join(COMPANY, sname))
        vault = read_vault(os.path.join(VAULT, vname))
        if not src:
            summary.append((dom, 0, len(vault), 0, 0))
            continue

        v_bi = [(vid, bigrams(txt)) for vid, txt in vault]
        hit, missing = set(), []
        for sid, stxt in src:
            sb = bigrams(stxt)
            best, best_id = 0.0, None
            for vid, vb in v_bi:
                j = overlap(sb, vb)
                if j > best:
                    best, best_id = j, vid
            if best >= THRESH:
                hit.add(sid)
                prov.append((dom, sid, best_id, "%.2f" % best))
            else:
                missing.append((sid, stxt, best, best_id))

        summary.append((dom, len(src), len(vault), len(hit), len(missing)))

        # 真漏清单
        mf = os.path.join(META, "missing-%s.md" % dom)
        with open(mf, "w", encoding="utf-8", newline="\n") as f:
            f.write("# %s 未收录源条目（%d 条）\n\n" % (dom, len(missing)))
            f.write("> **本文件为生成物**，由 tools/build_provenance.py 每次重跑覆盖，"
                    "不要手工编辑；要改判据请改生成器。\n")
            f.write("> 由 `tools/build_provenance.py` 生成。相似度阈值 %.2f。\n" % THRESH)
            f.write("> 「最高相似」供人工判断是否其实已收（改写幅度大时会低估）。\n\n")
            for sid, stxt, best, best_id in missing:
                # 源原文可能还会 %HANAKO% 这类旧符号，写出前统一成库内既定符号
                stxt = stxt.replace("%HANAKO%", "%AGENT_HOME%")
                f.write("- **[%s]** %s\n  - 最高相似 %.2f → %s\n" % (sid, stxt, best, best_id))

    # 2026-12-15：任一源都读不到（COMPANY/VAULT 环境变量不对）= 拒写，别把整张表洗成只有表头
    if not any(s[1] for s in summary):
        print("没有可读的源（COMPANY/VAULT 环境变量对了吗？）——不写 provenance-map.tsv。")
        return 2

    pf = os.path.join(META, "provenance-map.tsv")
    # 2026-12-15：单域模式（only）只重算该域，其他域旧行要保留（之前会整表覆盖）
    old_rows = []
    if only and os.path.isfile(pf):
        for line in open(pf, encoding="utf-8").read().splitlines()[1:]:
            if line.strip() and line.split("\t")[0] != only:
                old_rows.append(line)
    with open(pf, "w", encoding="utf-8", newline="\n") as f:
        f.write("域\t源编号\t库内编号\t相似度\n")
        for line in old_rows:
            f.write(line + "\n")
        for row in prov:
            f.write("\t".join(row) + "\n")

    print("%-5s %6s %6s %6s %6s %s" % ("域", "源数", "库数", "命中", "真漏", "收录率"))
    tot_s = tot_v = tot_h = tot_m = 0
    for dom, ns, nv, nh, nm in summary:
        rate = ("%.0f%%" % (100.0 * nh / ns)) if ns else "-"
        print("%-5s %6d %6d %6d %6d %s" % (dom, ns, nv, nh, nm, rate))
        tot_s += ns
        tot_v += nv
        tot_h += nh
        tot_m += nm
    print("-" * 46)
    print("%-5s %6d %6d %6d %6d %s" % ("合计", tot_s, tot_v, tot_h, tot_m,
                                       ("%.0f%%" % (100.0 * tot_h / tot_s)) if tot_s else "-"))
    print("\n映射表：%s" % pf)
    print("真漏清单：%s\\missing-<域>.md" % META)
    return 0


if __name__ == "__main__":
    sys.exit(main())
