# -*- coding: utf-8 -*-
"""从 reading.md 提取每页文本要点（前 N 字），用于写 intent-cards。"""
import re
import sys
from pathlib import Path

WIDTH = 80
for arg in sys.argv[1:]:
    md = Path(arg)
    if not md.exists():
        print(f"!! missing {md}")
        continue
    text = md.read_text(encoding="utf-8")
    sec = text.split("五之二")[-1] if "五之二" in text else text
    print(f"===== {md.parent.name} =====")
    for line in sec.splitlines():
        m = re.match(r"\*\*\[(\d+)\]\*\*\s*(.*)", line)
        if m:
            t = re.sub(r"\s+", " ", m.group(2).strip())
            print(f"p{int(m.group(1)):02d}| {t[:WIDTH]}")
