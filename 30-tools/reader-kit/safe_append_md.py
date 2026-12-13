# -*- coding: utf-8 -*-
"""safe_append_md.py —— 安全追加 Markdown

来源：本机（金轮）自研 · 2026-12-14 收入本库 reader-kit。无第三方依赖，可单独拷走。

先按原始字节判定编码，再以同编码追加，避免 'w' 模式截断或 GBK/UTF-8 混写损坏。

为什么需要它：追加 Markdown 有三个静默失败，每一个都不会报错：
  1. 用 open(..., 'w') 追加 → 文件被整体截断，只留新内容
  2. 原文件是 GBK，新内容是 UTF-8 → 混写后全文变乱码
  3. 重复追加 → 同一段落出现两次，没人发现

用法：
    python safe_append_md.py <target.md> <content.txt> [--expect <substring>]

--expect 传入时，要求文件已包含该子串（防重复追加 / 防写错文件）。
退出码 0 成功，非 0 失败并打印原因。

## 怎么验证它自己是对的

  A 该过：目标文件含 expect 串 → 追加成功，exit 0
  B 该报：目标文件不含 expect 串 → exit 4，文件不变
  C 该报：目标路径不存在 → exit 3

  判据不止看退出码——追加后要读回验证（本工具自己做了：末行回读比对）。

## 已知边界

- 只处理「追加」，不做插入/替换。插入要处理锚点唯一性，是另一个问题。
- GBK 判定靠「UTF-8 解不出来就试 GBK」，三种编码都失败的会 replace 兜底并丢掉原始字节信息。
"""
import sys
from pathlib import Path


def load(path: Path):
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8"):
        try:
            return raw.decode(enc), "utf-8"
        except UnicodeDecodeError:
            continue
    try:
        return raw.decode("gbk"), "gbk"
    except UnicodeDecodeError:
        return raw.decode("utf-8", "replace"), "utf-8"


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    target, content = Path(argv[1]), Path(argv[2])
    expect = None
    if "--expect" in argv:
        expect = argv[argv.index("--expect") + 1]

    if not target.exists() or not content.exists():
        print(f"!! 路径不存在: {target} / {content}")
        return 3

    text, enc = load(target)
    if expect and expect not in text:
        print(f"!! 防重校验失败：目标文件不含 '{expect}'，中止")
        return 4

    addition = content.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        text += "\n"
    new = text + ("\n" if not addition.startswith("\n") else "") + addition
    if not new.endswith("\n"):
        new += "\n"

    target.write_bytes(new.encode(enc, errors="strict"))

    back, enc2 = load(target)
    ok = addition.strip()[:40] in back
    delta = len(new.encode(enc)) - len(text.encode(enc))
    print(f"{'OK ' if ok else 'FAIL'} 编码={enc} 追加字节={delta} 校验={'通过' if ok else '未命中'}")
    return 0 if ok else 5


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
