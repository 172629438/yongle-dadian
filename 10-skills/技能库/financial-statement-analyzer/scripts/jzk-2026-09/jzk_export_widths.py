# -*- coding: utf-8 -*-
"""从 calib.pdf 导出全部实测文本宽度 → calib_widths.txt。"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import fitz

PDF = r"C:\Users\LENOVO\.hanako\_tmp\jzk_sep\calib.pdf"
OUT = r"C:\Users\LENOVO\.hanako\_tmp\jzk_sep\calib_widths.txt"

pdf = fitz.open(PDF)
rows = []
for page in pdf:
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = s['text'].strip()
                if t:
                    x0, y0, x1, y1 = s['bbox']
                    rows.append((round(y0, 1), round(x0, 1), t.replace(' ', ''), round(x1 - x0, 2)))
rows.sort()
with open(OUT, 'w', encoding='utf-8') as f:
    for y, x0, t, w in rows:
        f.write("%-30s\t%6.2f\n" % (t, w))
print("saved:", OUT, len(rows), "entries")
