#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sanitize_check.py · 脱敏三重检查

第一重：路径白名单（扫绝对路径残留）
第二重：内容正则（凭据 / 邮箱 / 密钥）
第三重：关键词逐文件（人工复核清单，脚本只负责列出候选）

用法：
  python tools/sanitize_check.py            # 全库扫描，出报告
  python tools/sanitize_check.py --report   # 写 90-meta/sanitization-report.md
"""
import os
import re
import sys
import json
import argparse
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 第一重：不该出现的绝对路径（本机残留）
PATH_PATTERNS = [
    (r"[A-Za-z]:\\Users\\[A-Za-z0-9_]+", "用户目录绝对路径"),
    (r"[A-Za-z]:\\DS\s?work", "工作台绝对路径"),
    (r"[A-Za-z]:\\Users\\LENOVO", "本机用户名"),
    (r"[A-Za-z]:\\Users\\Administrator", "本机用户名"),
    # 2026-12-24（库主人「公开前把挂账的机制待办结清」）：删掉旧 `%HANAKO%` 模式。
    # 库规范本就使用百分号命名空间符号（%AGENT_HOME% / %WORKBENCH% …），
    # 把命名空间符号当路径残留是规则冲突。PATH_PATTERNS 只查实际绝对路径（盘符 / 用户目录 / 内网地址）。
    # 2026-12-16（应 J-01/R-01）：内网地址／网段（RFC1918）。
    # 之前三重全绿对「内网拓扑」是盲的——安全与逆向.md 的 172.16.255.0/24 就这样漏出去。
    # 只管不属技能库的原创层（技能库只跑 SECRET_PATTERNS，不跑 PATH_PATTERNS）。
    (r"(?<![\d.])(?:10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.\d{1,3}(?![\d])", "内网地址/网段"),
]

# 第二重：凭据 / 隐私模式
SECRET_PATTERNS = [
    (r"sk-[A-Za-z0-9]{16,}", "API 密钥"),
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "GitHub token（ghp/gho/ghu/ghs/ghr 全形态）"),
    (r"github_pat_[A-Za-z0-9_]{20,}", "GitHub PAT"),
    (r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}", "JWT"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "私钥块"),
    (r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b", "邮箱"),
    (r"\b1[3-9]\d{9}\b", "手机号"),
    (r"\b\d{17}[\dXx]\b", "身份证号"),
    (r"base_token[^,\n]{0,10}[:=][^,\n]{8,}", "飞书 base token"),
    # v2.10.5：凭据文件名。即使不写值，写出「token 在这个文件、是这个类型、scopes 是这些」
    # 本身就是攻击面信息。2026-12-11 在 01-core/能力边界自述.md 里真撞到。
    (r"(?i)(credentials|server-info|auth)\.(yaml|yml|json)", "凭据/会话文件名"),
    (r"gho_|ghu_|ghs_|ghr_", "GitHub token 前缀"),
]

# 凭据文件名检查的白名单：这几份文件本来就在讲「哪些文件属于凭据类」，
# 命中是它们的职责，不是泄露。
SECRET_SKIP_FILES = {"sanitization.md", "sanitization-appendix.md", "sanitize_check.py",
                     "intake.py", "sanitization-report.md"}

# 第三重：关键词分两级
# BLOCK_KW 命中 = 必须处理（指向真客户、真账号、真机器）
# INFO_KW 命中 = 允许保留（仓名与平台名，属于「来源可追」必需信息）
BLOCK_KW = [
    # GitHub 账号名不加回必挡词（虽然仓库现在是 private）：
    # README 的 clone 命令里写了真实地址，其他 agent 靠它拉库；
    # 把账号名当必挡词会让「主页写可用的地址」与「脱敏全绿」二选一。
    # 它属于 INFO_KW 的定位：来源可追的必需信息，允许保留。
    "隆基", "精控", "LENOVO", "Administrator", "小老板",
]
INFO_KW = [
    "Hana-home", "Hana-company", "DSH-home", "DSH-company",
    "hanako", "金轮", "OpenHanako",
]

# 兼容旧名：KEYWORDS 保留但不再单独使用
KEYWORDS = BLOCK_KW + INFO_KW

SKIP_DIRS = {".git", "__pycache__", "node_modules"}
# 2026-12-24：_inbox 从 SKIP_DIRS 移除 → 纳入脱敏扫描（原豁免：待审素材区不入库）。
# 挂账：audit-log「_inbox 纳入脱敏扫描」；库主人 2026-12-24 指令在公开前结清。
# 自指排除：检查器与报告本身必然包含被检查的词，不计入统计（报告里会声明）
# 2026-12-13 扩充：脱敏/导入工具本身必须含待脱敏词表与源仓路径，
# 否则它无法工作。豁免它们不等于放水——它们的**输出**照样要过本检查器一遍。
SKIP_FILES = {
    "sanitize_check.py", "intake.py", "sanitization-report.md",
    "desensitize_pass2.py",   # 二轮脱敏的替换表
    "import_source.py",       # 路径正则（硬编码路径已于 2026-12-13 改走 YD_REPOS_DIR）
    "build_provenance.py",    # read_vault 的单编号/双编号处理正则
    # diff_by_text.py / compare_company.py 2026-12-13 已撤豁免：
    # 它们原来只因为「含源库路径」被豁免，而路径已改走 YD_REPOS_DIR，理由不再成立。
    "check_exempt_kw.py",     # 它必须包含 BLOCK_KW 词表才能检查别人——与本条第一句同理
    "_yd_roots.json",         # 本机源仓路径配置，已在 .gitignore 里，不入库
    "_reading_ledger.json",   # 读库进度账本：内容是文件路径清单（含技能名），不是文档正文；也不入库
}

# 报告里展示命中片段时先掩码，否则报告本身会把泄漏串写进库
# 2026-12-13 补：原来只 mask 旧命名空间，**账号名没 mask**——
# 结果报告里写了「验证记录.md 含 <账号>×1」，把账号名写进了报告。
# 是 check_exempt_kw.py 上线后扫出来的（新规上线十分钟内抓到第三处）。
MASK = [
    ("%HANAKO%", "[旧命名空间]"),
    ("172629438", "[账号]"),
]


def mask(s):
    for a, b in MASK:
        s = s.replace(a, b)
    return s


# 外部收录内容：不适用本库的「原创文档」规则。
# 它们带着别的项目的示例路径与术语，要求它们过本库的路径/关键词白名单等于要求别人的书改词。
# **但凭据扫描照跑**——真密钥在哪个目录都是事故。
EXTERNAL_PREFIX = "10-skills/技能库/"
# 技能库的索引文件也算收录内容：它的词来自被收录技能的 description，
# 要求它过本库客户名白名单 = 要求读者搜不到自己库里的东西。
EXTERNAL_FILES = {"技能总表.md"}

def scan():
    path_hits, secret_hits, kw_hits, ext_secret = [], [], [], []
    total = 0
    ext_total = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn in SKIP_FILES or fn.startswith("missing-"):
                # missing-*.md 是 build_provenance 生成的待办工作单（每次重跑覆盖），
                # 内容为源库条目原文，不是正式库内容，不计入脱敏统计
                continue
            if not fn.endswith((".md", ".py", ".txt", ".json", ".yaml", ".yml", ".js", ".mjs")):
                continue
            fp = os.path.join(dirpath, fn)
            rel = os.path.relpath(fp, ROOT).replace(os.sep, "/")
            is_ext = rel.startswith(EXTERNAL_PREFIX) or fn in EXTERNAL_FILES
            if is_ext:
                ext_total += 1
            else:
                total += 1
            try:
                with open(fp, encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except Exception:
                continue
            if is_ext:
                # 技能库：只查凭据，查到的单列，不计入主统计
                for pat, label in SECRET_PATTERNS:
                    for m in re.finditer(pat, text):
                        ext_secret.append({"file": rel, "label": label, "hit": m.group(0)[:40]})
                continue
            for pat, label in PATH_PATTERNS:
                for m in re.finditer(pat, text):
                    path_hits.append({"file": rel, "label": label, "hit": m.group(0)[:60]})
            skip_secret = os.path.basename(fn) in SECRET_SKIP_FILES
            for pat, label in ([] if skip_secret else SECRET_PATTERNS):
                for m in re.finditer(pat, text):
                    secret_hits.append({"file": rel, "label": label, "hit": m.group(0)[:40]})
            # 关键词：只记文件与次数，不记上下文（避免报告本身泄露）
            blocked_kw = {k: text.count(k) for k in BLOCK_KW if k in text}
            info_kw = {k: text.count(k) for k in INFO_KW if k in text}
            if blocked_kw or info_kw:
                kw_hits.append({"file": rel,
                                "block": blocked_kw,
                                "info": info_kw,
                                "total": sum(blocked_kw.values()) + sum(info_kw.values())})
    return {"scanned": total, "path": path_hits, "secret": secret_hits, "keyword": kw_hits,
            "ext_scanned": ext_total, "ext_secret": ext_secret}


def render(r):
    lines = [
        "# 脱敏报告 · Sanitization Report",
        "",
        "> **本文件为生成物 · 原创。** 由 `tools/sanitize_check.py` 自动生成，不手改。",
        f"> 生成：{date.today().isoformat()} · 脚本：`tools/sanitize_check.py`",
        f"> 扫描文件：**{r['scanned']}** 个（.md / .py / .txt / .json / .yaml / .js / .mjs）",
        "> **自指排除**：本报告与两个检查脚本自身不计入统计——它们必然包含被检查的词。",
        "",
        "## 第一重 · 路径白名单",
        "",
    ]
    if r["path"]:
        lines.append(f"**命中 {len(r['path'])} 处。** 逐条处置：")
        lines.append("")
        lines.append("| 文件 | 类型 | 命中片段 |")
        lines.append("|---|---|---|")
        for h in r["path"][:80]:
            lines.append(f"| `{h['file']}` | {h['label']} | `{mask(h['hit'])}` |")
        if len(r["path"]) > 80:
            lines.append(f"| … | 其余 {len(r['path'])-80} 处 | 见脚本输出 |")
    else:
        lines.append("**0 命中。** 全库无本机绝对路径。")

    lines += ["", "## 第二重 · 内容正则（凭据 / 隐私）", ""]
    if r["secret"]:
        lines.append(f"**命中 {len(r['secret'])} 处，必须逐条处置。**")
        lines.append("")
        lines.append("| 文件 | 类型 | 命中 |")
        lines.append("|---|---|---|")
        for h in r["secret"][:80]:
            lines.append(f"| `{h['file']}` | {h['label']} | `{mask(h['hit'])}` |")
    else:
        lines.append("**0 命中。** 无密钥、无私钥、无邮箱、无手机号、无身份证号。")

    lines += ["", "## 第三重 · 关键词逐文件（人工复核清单）", ""]
    blocked_files = [h for h in r["keyword"] if h["block"]]
    info_files = [h for h in r["keyword"] if not h["block"]]
    if blocked_files:
        lines.append(f"**必挡级：{len(blocked_files)} 个文件命中客户名 / 账号 / 机器名。**")
        lines.append("")
        lines.append("| 文件 | 命中词（次数） |")
        lines.append("|---|---|")
        for h in blocked_files[:60]:
            kws = " · ".join(f"{k}×{v}" for k, v in h["block"].items())
            lines.append(f"| `{h['file']}` | {kws} |")
        lines.append("")
    else:
        lines.append("**必挡级：0 命中。** 无客户名、无账号、无机名。")
        lines.append("")
    if info_files:
        lines.append(f"保留级：{len(info_files)} 个文件含仓名或平台名（来源可追，允许保留）。")
        lines.append("")
        lines.append("| 文件 | 保留词（次数） |")
        lines.append("|---|---|")
        for h in sorted(info_files, key=lambda x: -x["total"])[:30]:
            kws = " · ".join(f"{k}×{v}" for k, v in h["info"].items())
            lines.append(f"| `{h['file']}` | {kws} |")
        if len(info_files) > 30:
            lines.append(f"| … | 其余 {len(info_files)-30} 个 |")
        lines.append("")
        lines.append("**这些一律保留**：编辑原则第七条要求来源可追。删了仓名，读者就不知道这份判据是谁的经验。")
    else:
        lines.append("保留级：0 命中。")
    lines += ["", "---", "",
              "## 总结", "",
              f"| 重 | 命中 | 判定 |",
              "|---|---:|---|",
              f"| 路径白名单 | {len(r['path'])} | {'需修' if r['path'] else '通过'} |",
              f"| 内容正则 | {len(r['secret'])} | {'**阻断**' if r['secret'] else '通过'} |",
              f"| 必挡关键词 | {len(blocked_files)} | {'需修' if blocked_files else '通过'} |",
              f"| 保留关键词 | {len(info_files)} | 允许保留（来源可追） |",
              "",
              "---",
              "",
              "## 外部收录内容（不适用本库原创规则）",
              "",
              f"`10-skills/技能库/` 下 **{r.get('ext_scanned', 0)}** 个文件是四个源仓的第三方技能原样收录。",
              "它们带着自己的示例路径与术语——要求它们过本库的路径/关键词白名单，等于要求别人的书改词。",
              "",
              f"**但凭据扫描照跑：命中 {len(r.get('ext_secret', []))} 处。**",
              "",
              ""]
    ext = r.get("ext_secret", [])
    if ext:
        from collections import Counter
        c = Counter(h["label"] for h in ext)
        lines.append("| 类型 | 处数 |")
        lines.append("|---|---:|")
        for k, v in c.most_common():
            lines.append(f"| {k} | {v} |")
        lines += ["",
                  "**已人工核查结论（2026-12-14）**：以上命中逐类看过，**无真凭据**——",
                  "邮箱/手机号/身份证是文档示例与联系人，私钥块是鸿蒙官方文档里的字符串拼接代码",
                  "（`'-----BEGIN PRIVATE KEY-----\\n' +` 这种），JWT 是过期示例。",
                  "",
                  "> 判定方法：用更严的正则（要求真实长度与字符集）重扫一遍，结果 0 命中；",
                  "> 再逐个看上下文。**`gh[puosr]_` 与 `base_` 前缀的宽匹配会命中占位符**，那不是泄露。",
                  ""]
    else:
        lines += ["无命中。", ""]
    lines += ["> 若将来真的收录了带真密钥的技能，本条会在 ext_secret 里报出来（**不参与退出码**，需人看报告确认）。**不要因为“反正都是示例”就关掉这条。**"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true", help="写 90-meta/sanitization-report.md")
    args = ap.parse_args()
    r = scan()
    if args.report:
        out = os.path.join(ROOT, "90-meta", "sanitization-report.md")
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(render(r))
        print(f"报告已写入 {out}")
    bf = [h for h in r["keyword"] if h["block"]]
    print(json.dumps({"scanned": r["scanned"], "path": len(r["path"]),
                      "secret": len(r["secret"]), "block_kw": len(bf),
                      "info_kw": len(r["keyword"]) - len(bf),
                      "ext_scanned": r.get("ext_scanned", 0),
                      "ext_secret": len(r.get("ext_secret", []))},
                     ensure_ascii=False))
    return 0 if not r["secret"] and not r["path"] and not bf else 1


if __name__ == "__main__":
    sys.exit(main())
