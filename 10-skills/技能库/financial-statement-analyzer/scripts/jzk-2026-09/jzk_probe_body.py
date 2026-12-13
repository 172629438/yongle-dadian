# -*- coding: utf-8 -*-
"""探测 5 月范本 docx 的 body 结构：段落 runs / 表格单元格 runs，供文本替换脚本设计。"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document
from docx.oxml.ns import qn

SRC = r"C:\Users\LENOVO\Desktop\1\聚之凯2026年5月财务数据分析报告.docx"
doc = Document(SRC)
body = doc.element.body

pi = 0
ti = 0
for child in body.iterchildren():
    tag = child.tag.split('}')[1]
    if tag == 'p':
        runs = child.findall(qn('w:r'))
        texts = []
        for r in runs:
            t = r.findall(qn('w:t'))
            texts.append(''.join(x.text or '' for x in t))
        full = '|'.join(texts)
        # 看是否含图片/域等
        extras = set()
        for r in runs:
            for c in r.iterchildren():
                ctag = c.tag.split('}')[1]
                if ctag not in ('rPr', 't'):
                    extras.add(ctag)
        print("[P%02d] runs=%d extras=%s text=%s" % (pi, len(runs), sorted(extras) or '-', full[:100]))
        pi += 1
    elif tag == 'tbl':
        rows = child.findall(qn('w:tr'))
        print("[TABLE %d] rows=%d" % (ti, len(rows)))
        for ri, tr in enumerate(rows):
            cells = tr.findall(qn('w:tc'))
            cellinfo = []
            for ci, tc in enumerate(cells):
                ps = tc.findall(qn('w:p'))
                runcnt = len(tc.findall('.//' + qn('w:r')))
                txt = ''.join(t.text or '' for t in tc.iter(qn('w:t')))
                cellinfo.append("c%d(runs=%d,p=%d):%s" % (ci, runcnt, len(ps), txt[:32]))
            print("   r%d: %s" % (ri, ' || '.join(cellinfo)))
        ti += 1
    else:
        print("[OTHER] %s" % tag)

# sectPr 检查
sect = body.find(qn('w:sectPr'))
print()
print("sectPr children:", [c.tag.split('}')[1] for c in sect] if sect is not None else None)
