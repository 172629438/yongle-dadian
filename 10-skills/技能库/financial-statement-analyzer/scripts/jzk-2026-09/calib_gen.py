# -*- coding: utf-8 -*-
"""标定实验：生成测试 docx（9月全部表格文本，9.5pt 微软雅黑，表头加粗），
Word 渲染 PDF 后实测每串真实宽度。"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

OUT_DIR = r"C:\Users\LENOVO\.hanako\_tmp\jzk_sep"
DOCX = os.path.join(OUT_DIR, "calib.docx")
PDF = os.path.join(OUT_DIR, "calib.pdf")

# (文本, 是否加粗)
items = [
    ("项目", True), ("本期（2026年1-9月）", True), ("上期", True), ("变动幅度", True),
    ("费用项目", True), ("2026年1-9月", True), ("2025年1-9月", True),
    ("2026年9月30日", True), ("2025年12月31日（年初）", True), ("变动分析", True),
    ("营业收入", False), ("4,938,987.68", False), ("3,916,999.42（2025年1-9月）", False), ("+26.09%", False),
    ("净利润", False), ("-753,850.30", False), ("-656,208.99（2025年1-9月）", False), ("亏损扩大14.88%", False),
    ("资产总计", False), ("6,748,119.80", False), ("6,476,867.84（年初）", False), ("+4.19%", False),
    ("负债合计", False), ("3,229,917.48", False), ("2,204,815.22（年初）", False), ("+46.49%", False),
    ("销售费用", False), ("64,729.85", False), ("42,162.26", False), ("+53.53%", False),
    ("管理费用", False), ("1,028,810.61", False), ("1,002,597.71", False), ("+2.61%", False),
    ("财务费用", False), ("199,581.16", False), ("32,685.55", False), ("+510.61%", False),
    ("研发费用", False), ("0.00", False), ("24,824.59", False), ("-100.00%", False),
    ("应收账款", False), ("1,952,076.40", False), ("2,335,232.63", False), ("下降16.41%，转为票据", False),
    ("应收票据", False), ("408,541.09", False), ("新增，票据结算增加", False),
    ("存货", False), ("1,789,403.51", False), ("1,411,801.62", False), ("增长26.75%，备货增加", False),
    ("应付账款", False), ("297,447.97", False), ("380,174.37", False), ("下降21.76%", False),
    ("其他应付款", False), ("2,427,475.21", False), ("1,241,615.56", False), ("增长95.51%", False),
    ("实收资本", False), ("7,250,000.00", False), ("未分配利润", False),
    ("-3,731,797.68", False), ("-2,977,947.38", False), ("-25.31%", False),
    ("所有者权益合计", False), ("3,518,202.32", False), ("4,272,052.62", False), ("-17.65%", False),
]

doc = Document()
sec = doc.sections[0]
from docx.shared import Cm
sec.page_width = Cm(29.7)   # 横过来更保险
sec.page_height = Cm(21.0)

for txt, bold in items:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0); pf.space_after = Pt(0)
    r = p.add_run(txt)
    r.font.name = '微软雅黑'
    r.font.size = Pt(9.5)
    r.font.bold = bold
    r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
doc.save(DOCX)
print("calib docx saved:", DOCX, len(items), "items")

# ---- Word COM 渲染 ----
import win32com.client as wc
import pythoncom
pythoncom.CoInitialize()
app = wc.DispatchEx("Word.Application")
try:
    app.Visible = False
    app.DisplayAlerts = 0
    d = app.Documents.Open(DOCX, ReadOnly=True, AddToRecentFiles=False, ConfirmConversions=False)
    try:
        d.SaveAs2(PDF, FileFormat=17)
    finally:
        d.Close(False)
finally:
    app.Quit()
print("calib pdf saved")

# ---- 实测 ----
import fitz
pdf = fitz.open(PDF)
widths = {}
for page in pdf:
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = s['text'].strip()
                if t:
                    x0, y0, x1, y1 = s['bbox']
                    widths[t] = round(x1 - x0, 2)
print("measured:", len(widths), "spans")
out = os.path.join(OUT_DIR, "calib_widths.txt")
with open(out, 'w', encoding='utf-8') as f:
    for txt, bold in items:
        wpx = widths.get(txt)
        # PDF 文本提取会在 CJK 与西文间插空格，模糊匹配
        if wpx is None:
            for k, v in widths.items():
                if k.replace(' ', '') == txt.replace(' ', ''):
                    wpx = v
                    break
        f.write("%s\t%.2f\t%s\n" % (txt, wpx if wpx else -1, "B" if bold else "N"))
print("widths ->", out)
