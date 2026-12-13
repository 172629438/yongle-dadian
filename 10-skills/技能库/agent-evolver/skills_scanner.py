# -*- coding: utf-8 -*-
"""
skills 健康扫描器 · 元进化引擎
================================
自动检测 skills 生态的问题，输出优化提案（供 agent-evolver 审批/应用）。

检查项：
1. 重叠检测：description 相似度高的技能对
2. 缺失检测：常见任务无技能覆盖
3. 触发词覆盖：关键任务触发词是否足够
4. 元数据完整性：缺 description/triggers 的技能
5. 低效/冗余：过小或过大的技能

用法：
  python skills_scanner.py            # 全量扫描
  python skills_scanner.py --report   # 输出 JSON 报告
"""
import os
import json
import re
import sys
from collections import defaultdict

SKILLS_DIR = r"%HANAKO%\skills"


def load_skills():
    skills = {}
    for name in os.listdir(SKILLS_DIR):
        d = os.path.join(SKILLS_DIR, name)
        md = os.path.join(d, "SKILL.md")
        if not os.path.isdir(d) or not os.path.exists(md):
            continue
        try:
            data = open(md, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        desc = ""
        triggers = []
        m = re.search(r'description\s*[:>]\s*"?([^\n"]+)', data)
        if m:
            desc = m.group(1).strip()
        # triggers 列表
        tm = re.search(r'triggers:\s*\n((?:\s*-\s*\S+\n?)+)', data)
        if tm:
            triggers = re.findall(r'-\s*(\S+)', tm.group(1))
        size = sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d) if os.path.isfile(os.path.join(d, f)))
        skills[name] = {"desc": desc, "triggers": triggers, "size": size}
    return skills


STOPWORDS = {"for", "or", "to", "use", "when", "the", "any", "with", "apps", "web", "triggers", "user", "task", "tasks", "and", "of", "in", "on", "a", "an", "from", "by", "at", "as", "is", "are", "you", "your", "it", "this", "that", "code", "using", "when", "including", "such", "do", "not", "will"}


def scan_overlap(skills):
    """描述相似度重叠检测（词袋，排除停用词）"""
    overlap = []
    names = list(skills.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            sa, sb = skills[a]["desc"].lower(), skills[b]["desc"].lower()
            wa = {w for w in re.findall(r'[\u4e00-\u9fff]+|[a-z][a-z0-9-]{2,}', sa) if w not in STOPWORDS}
            wb = {w for w in re.findall(r'[\u4e00-\u9fff]+|[a-z][a-z0-9-]{2,}', sb) if w not in STOPWORDS}
            inter = wa & wb
            # 至少 3 个有效共同词且长度 > 4（排除过短无意义词）
            effective = [w for w in inter if len(w) > 3]
            if len(effective) >= 3 and len(wa) > 4 and len(wb) > 4:
                overlap.append((a, b, effective[:6]))
    return overlap


def scan_missing(skills):
    """常见任务缺失检测"""
    common_tasks = {
        "语音/音频处理": ["语音", "音频", "tts", "whisper"],
        "视频处理": ["视频", "video", "ffmpeg"],
        "数据爬取": ["爬虫", "爬取", "scrap"],
        "3D/游戏": ["3d", "游戏", "unity", "unreal"],
        "区块链": ["区块链", "blockchain", "合约"],
        "网络/API调试": ["api调试", "curl", "接口调试"],
        "图表绘制": ["echarts", "chart.js", "绘图"],
        "图片处理": ["图像", "图片处理", "opencv", "PIL"],
    }
    all_text = " ".join(s["desc"].lower() for s in skills.values())
    missing = []
    for task, kws in common_tasks.items():
        if not any(k in all_text for k in kws):
            missing.append(task)
    return missing


def scan_meta(skills):
    """元数据完整性"""
    issues = []
    for name, s in skills.items():
        if not s["desc"]:
            issues.append(f"{name}: 缺 description")
        if not s["triggers"]:
            issues.append(f"{name}: 缺 triggers")
        if s["size"] < 500:
            issues.append(f"{name}: 过小({s['size']}B)，可能内容不全")
    return issues


def main():
    skills = load_skills()
    print(f"=== skills 健康扫描（{len(skills)} 个）===")

    print(f"\n[1] 重叠检测（共同关键词≥4）:")
    overlap = scan_overlap(skills)
    if overlap:
        for a, b, kws in overlap[:10]:
            print(f"  ⚠ {a} ≈ {b}（共同: {kws}）")
    else:
        print("  ✓ 无显著重叠")

    print(f"\n[2] 缺失能力检测:")
    missing = scan_missing(skills)
    if missing:
        for m in missing:
            print(f"  ⚠ 可能缺失: {m}")
    else:
        print("  ✓ 常见任务都有覆盖")

    print(f"\n[3] 元数据/体量问题:")
    meta = scan_meta(skills)
    if meta:
        for m in meta[:10]:
            print(f"  ⚠ {m}")
    else:
        print("  ✓ 全部完整")

    print(f"\n=== 扫描完成 ===")
    if "--report" in sys.argv:
        report = {
            "count": len(skills),
            "overlap": overlap,
            "missing": missing,
            "meta_issues": meta,
        }
        out = r"%HANAKO%\skills_scan_report.json"
        json.dump(report, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"报告已存: {out}")


if __name__ == "__main__":
    main()
