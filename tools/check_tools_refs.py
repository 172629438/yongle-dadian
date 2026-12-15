#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_tools_refs.py · 补 link_check 的一个盲区

**本库原创。** 不来自任何来源仓。

为什么需要它（2026-12-13 读 link_check.py 源码时发现的）：
`tools/link_check.py` 的 `TOP_DIRS` **故意不收 `tools/`**（注释理由：源仓与本库都叫 tools，
撞名，会把源仓的 `tools/pptx_layout.py` 当成断链报出来）。

代价是：**本库 `tools/` 下的全部脚本引用是检查盲区。**
本库现有 38 个脚本（2026-12-15；这个数会变，以 tools/ 为准），正文里引用它们的地方不少——写错一个文件名，四件套不会报。

本脚本只查一件事：全库 md 里以 `` `tools/xxx.py` `` 形式出现的引用，文件是否真存在。
**它不改 link_check.py**（那是红区），只是把盲区单独补上。

用法：
  python tools/check_tools_refs.py        # 有问题退出码 1
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "__pycache__", "node_modules"}
REF = re.compile(r"`(tools/[A-Za-z0-9_\-]+\.py)`")
# 本库明确不存在的（属源仓的同名工具），写在这里才不报。
# 特例说明：`tools/verify_claim.py` / `tools/verify_write.py` 是**源仓路径**，
# 本库对应文件在 `30-tools/`（同两个脚本，换了一个层）。
# 收录物正文写的是源仓路径，按 link_check 的口径属「出处类」——但读者会照着找，
# 所以这里单独记一笔提醒，而不是静默忽略。
KNOWN_FOREIGN = {
    "tools/verify_claim.py", "tools/verify_write.py",
    "tools/pptx_layout.py", "tools/pptx_gate.py", "tools/pptx_align_check.py",
    "tools/pptx_render.py", "tools/pptx_font_check.py", "tools/pptx_font_replace.py",
    "tools/pptx_layout_audit.py", "tools/pptx_deep_dump.py", "tools/pptx_action_title.py",
    "tools/pptx_render_deck.py", "tools/design_tokens.py", "tools/layout_validator.py",
    "tools/skill_index.py", "tools/recall.py", "tools/experience_index.py",
    "tools/skill_router_build.py", "tools/experience_audit.py", "tools/memory_search.py",
    "tools/probe_mcp_stdio.py", "tools/tool_router.py", "tools/skill_usage_log.py",
    "tools/tool_usage_scan.py", "tools/task-driver-audit.py", "tools/task-driver-baseline.py",
    # 2026-12-15 读库复核：10-skills/技能库 技能原文引用的源仓 tools（原样搬运，本库无此脚本）
    "tools/longi_deck_kit.py", "tools/vision_qa.py", "tools/grabber.py", "tools/longi_tokens.py",
    "tools/afl_cov_compare.py", "tools/badchar_scan.py", "tools/ess_charts.py", "tools/ida_export_plugin.py",
}


def main():
    bad = []
    ok = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            try:
                text = io.open(p, encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            for ref in set(REF.findall(text)):
                if ref in KNOWN_FOREIGN:
                    continue
                if os.path.exists(os.path.join(ROOT, ref.replace("/", os.sep))):
                    ok += 1
                else:
                    bad.append((rel, ref))

    print(f"tools 引用：存在 {ok} 处 · 缺失 {len(bad)} 处")
    for src, ref in bad:
        print(f"  MISSING  {src} -> {ref}")
    if bad:
        print("判据：这些引用指向本库不存在的 tools 脚本——要么补文件，要么改引用。")
        return 1
    print("OK 全部指向存在的脚本")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
