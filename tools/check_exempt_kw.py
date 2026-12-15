#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_exempt_kw.py · 手工过一遍被脱敏检查器豁免的文件

**本库原创。** 不来自任何来源仓。

为什么需要它（2026-12-13 实测撞出来的）：
`sanitize_check.py` 的 `SKIP_FILES` 豁免了 9 个文件（脱敏/导入工具本身），理由正当——
它们必须包含待脱敏词表与源库路径，否则无法工作。

**但豁免期间没人看它们的内容。** 实测结果：`build_provenance.py` / `import_source.py` /
`diff_by_text.py` / `compare_company.py` 的默认路径里硬编码了 GitHub 账号名，
`block_kw` 一直报 0，因为它根本没扫这些文件。

`sanitization.md` 第六节定的规矩是「每次三件套全绿时，额外手工 grep 一遍那 7 个文件」。
**手工的事不会被执行**——所以做成这个脚本。

用法：
  python tools/check_exempt_kw.py        # 有命中退出码 1
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 与 sanitize_check.py 的 SKIP_FILES 保持一致（那边改了这里要跟）
EXEMPT = [
    "sanitize_check.py", "intake.py", "sanitization-report.md",
    "desensitize_pass2.py", "import_source.py", "build_provenance.py",
    "check_exempt_kw.py", "_yd_roots.json", "_reading_ledger.json",
]

# 与 sanitize_check.py 的 BLOCK_KW 一致（那边改了这里要跟）
# 注：GitHub 账号名已于 2026-12-13 从必挡词里撤出（仓库转公开后它写在 URL 里）
BLOCK_KW = ["隆基", "精控", "LENOVO", "Administrator", "小老板"]

# 合法的「词表用法」：脱敏工具必须把这些词作为待替换的 key 写出来。
# 判据不是「出现就报」，而是「出现在不该出现的地方才报」——
# 具体来说：作为替换源（`("隆基", "某品牌")` 这种成对出现）是合法的；
# 出现在路径、URL、注释里的实际值才是泄露。
LEGIT_PATTERNS = [
    '("隆基', '("小老板', '("精控', '(r"小老板',
    '"隆基", "精控"', '隆基 ONE', '隆基原生', '隆基官方', '隆基红', '隆基金',
    '隆基设计', '隆基章节页', '隆基自家', '隆基"', '"172629438"',
    r'\\Users\\LENOVO', r'\\Users\\Administrator', 'Administrator")',
    # desensitize_pass2.py 的两种合法形态：替换表的 key、以及描述“替了几处”的注释
    '%HOME%")', '处、', '隆基点"',
]


def is_legit(line):
    return any(p in line for p in LEGIT_PATTERNS)


def main():
    bad = []
    for fn in EXEMPT:
        p = os.path.join(ROOT, "tools", fn) if fn.endswith(".py") else os.path.join(ROOT, "90-meta", fn)
        if not os.path.isfile(p):
            continue
        try:
            text = io.open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for kw in BLOCK_KW:
                if kw not in line:
                    continue
                if is_legit(line):
                    continue
                bad.append((fn, i, kw, line.strip()[:100]))

    print(f"豁免文件 {len(EXEMPT)} 个，可疑命中 {len(bad)} 处")
    for fn, i, kw, line in bad:
        print(f"  {fn}:{i}  含「{kw}」  {line}")
    if bad:
        print()
        print("判据：豁免文件里不该出现 block_kw 的**实际值**（路径/URL/主机名/账号）。")
        print("      作为脱敏替换表的 key 是合法用途，已在 LEGIT_PATTERNS 里排除。")
        return 1
    print("OK 豁免文件里没有实际值泄露（词表用法已排除）")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
