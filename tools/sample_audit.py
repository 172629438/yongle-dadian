# -*- coding: utf-8 -*-
"""sample_audit.py — 逐条抽检：把相似度最低的一批条目原文并排打出

**本库原创。** 不来自任何来源仓。

compare_source.py 给了全量相似度，但「相似度低」不等于「失真」——
可能是脱敏删了参数，也可能是语义被改。这一步把最可疑的一批拉出来并排看，
由人逐条判是「改写」还是「失真」。

用法：
  python tools/sample_audit.py            # 默认最低 15 条
  python tools/sample_audit.py 30         # 最低 30 条
"""
import difflib
import os
import re
import sys

VAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "20-experience")
SRC = os.environ.get("HANA_SRC") or os.path.expanduser(
    os.path.join("~", ".hanako", "agents", "hanako", "experience"))

PAIRS = [
    ("输出质量与验证.md", "输出质量与验证.md"),
    ("代码审查.md", "代码审查.md"),
    ("工具与运行时.md", "工具与运行时.md"),
    ("语言与框架陷阱.md", "语言与框架陷阱.md"),
    ("模型协作.md", "模型协作.md"),
    ("工作流与协作.md", "工作流与协作.md"),
    ("记忆与定时任务治理.md", "记忆与定时任务治理.md"),
    ("安全与逆向.md", "安全与逆向.md"),
    ("数据与系统工程.md", "数据与系统工程.md"),
    ("前端与设计.md", "前端与设计.md"),
    ("文档与演示文稿.md", "文档与演示文稿.md"),
]

VAULT_ITEM = re.compile(r"\*\*([A-Z]\d+-\d+)\*\*[：:]\s*(.+)")
SRC_ITEM = re.compile(r"^\[([A-Z]\d+-\d+)\]\s*(.*)$")


def norm(s):
    s = re.sub(r"\*\*|`|【|】", "", s)
    return re.sub(r"\s+", "", s)


def main():
    if not os.path.isdir(SRC):
        print(f"源目录不存在：{SRC}（用 HANA_SRC 指过去）—— 不跑，避免假绿。")
        return 2
    top = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    pool = []
    for vname, sname in PAIRS:
        vp, sp = os.path.join(VAULT, vname), os.path.join(SRC, sname)
        if not (os.path.isfile(vp) and os.path.isfile(sp)):
            continue
        src = {}
        for line in open(sp, encoding="utf-8", errors="replace"):
            m = SRC_ITEM.match(line.strip())
            if m:
                k, b = m.group(1), m.group(2)
                if k not in src or len(b) > len(src[k]):
                    src[k] = b
        for line in open(vp, encoding="utf-8", errors="replace"):
            m = VAULT_ITEM.search(line)
            if not m:
                continue
            key, body = m.group(1), m.group(2)
            if key not in src:
                continue
            a, b = norm(body), norm(src[key])
            r = difflib.SequenceMatcher(None, a, b).ratio()
            if a and (a in b or b in a):
                r = max(r, 0.99)
            pool.append((r, vname.replace(".md", ""), key, body, src[key]))

    pool.sort()
    for r, name, key, vault_body, src_body in pool[:top]:
        print("\n" + "=" * 70)
        print("[%.2f] %s · %s" % (r, name, key))
        print("-" * 70)
        print("库：%s" % vault_body.strip())
        print("-" * 70)
        print("源：%s" % src_body.strip()[:600])
    print("\n共 %d 条可对比，已列最低 %d 条。" % (len(pool), min(top, len(pool))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
