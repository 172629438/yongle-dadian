# -*- coding: utf-8 -*-
"""desensitize_pass2.py — 补录条目的二轮脱敏

**本文件为原创。**

## 为什么需要
`tools/import_source.py` 只做了路径符号化，没做客户名 / 账号脱敏。
`tools/sanitize_check.py` 的 BLOCK_KW 拦下 17 处命中：
隆基 12 处、小老板 3 处、Administrator 1 处（另有 LONGi / longi_* 等英文变体需一并处理，
否则中文改了英文还在，等于没改）。

## 口径（依据 90-meta/通用性说明.md 第七节）
- **平台名可留**（Hana / DSH 等）——它是案例来源，抹了就不知可信度从哪来
- **客户名、账号、机器名必改**——它们指向真实主体，不是判据的一部分

## 用法
    python tools/desensitize_pass2.py            # 预览
    python tools/desensitize_pass2.py --write
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.path.join(ROOT, "20-experience")

# 顺序敏感：长串在前，避免短串先命中把长串切碎
REPL = [
    ("%HANAKO%", "%AGENT_HOME%"),          # 库内既定符号是 %AGENT_HOME%，%HANAKO% 会被检查器当成旧命名空间
    (r"C:\Users\Administrator", "%HOME%"),
    ("隆基 ONE OS", "某品牌 OS"),
    ("隆基 ONE", "某品牌 ONE"),
    ("隆基原生", "该品牌原生"),
    ("隆基官方", "该品牌官方"),
    ("隆基红", "品牌红"),
    ("隆基金", "品牌金"),
    ("隆基设计", "品牌设计"),
    ("隆基章节页", "该品牌章节页"),
    ("隆基自家", "该品牌自家"),
    ("散点图里隆基点", "散点图里品牌方点"),
    ("隆基", "某品牌"),
    ("LONGi ESS", "某品牌 ESS"),
    ("LONGiBank", "BrandBank"),
    ("LONGi", "该品牌"),
    ("longi_deck_kit", "brand_deck_kit"),
    ("longi-ess-intro", "brand-ess-intro"),
    ("logo_longi.png", "logo_brand.png"),
    ("longi_tokens", "brand_tokens"),
    ("小老板", "用户"),
]

# 正则替换：不依赖上下文字面串，重新导入后重跑本脚本即可自动修回。
# 这两处原文提到凭据文件名，被 sanitize_check 的「凭据文件名」规则拦下；
# 判据本身有价值（走 API 卸插件 / 无主锁排查），所以改写措辞而不删内容。
REPL_RE = [
    # 注意：原文里的 `.hanako` 前面是空格，不是反斜杠，所以不能以 `\\` 开头
    (re.compile(r"\.hanako\\server-info\.json"), "宿主数据目录的服务信息文件"),
    (re.compile(r"\.credentials\.yaml\.lock"), "凭据配置的 .lock 文件"),
    (re.compile(r"\.credentials\.yaml"), "凭据配置文件"),
]


def main():
    write = "--write" in sys.argv
    total = 0
    for name in sorted(os.listdir(VAULT)):
        if not name.endswith(".md"):
            continue
        path = os.path.join(VAULT, name)
        txt = open(path, encoding="utf-8").read()
        orig = txt
        n = 0
        for old, new in REPL:
            c = txt.count(old)
            if c:
                txt = txt.replace(old, new)
                n += c
        for pat, new in REPL_RE:
            txt, c = pat.subn(new, txt)
            n += c
        if n:
            total += n
            print("%-24s 替换 %d 处" % (name, n))
            if write and txt != orig:
                open(path, "w", encoding="utf-8", newline="\n").write(txt)
    print("\n合计 %d 处  %s" % (total, "已写入" if write else "预览模式，加 --write"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
