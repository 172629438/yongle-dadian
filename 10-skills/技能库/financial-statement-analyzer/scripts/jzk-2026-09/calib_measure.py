# -*- coding: utf-8 -*-
"""读取 calib.pdf 输出实测宽度对照（vs hmtx 预测），量化 Word 混排加宽规律。"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import fitz
from fontTools.ttLib import TTCollection

OUT_DIR = r"C:\Users\LENOVO\.hanako\_tmp\jzk_sep"
PDF = os.path.join(OUT_DIR, "calib.pdf")

# hmtx 预测器（常规体 + 加粗体）
col = TTCollection(r"C:\Windows\Fonts\msyh.ttc")
colb = TTCollection(r"C:\Windows\Fonts\msyhbd.ttc")
fonts = {}
for c, key in ((col, 'N'), (colb, 'B')):
    f = c.fonts[0]
    fonts[key] = (f, f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm)

def hmtx_width(txt, bold, sz=9.5):
    f, cmap, hmtx, upem = fonts['B' if bold else 'N']
    total = 0
    for ch in txt:
        if ord(ch) in cmap:
            total += hmtx[cmap[ord(ch)]][0]
        else:
            total += upem  # 缺失字符按全角估
    return total / upem * sz

# 实测宽度读取（去空格匹配）
pdf = fitz.open(PDF)
measured = []
for page in pdf:
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = s['text'].strip()
                if t:
                    x0, y0, x1, y1 = s['bbox']
                    measured.append((round(y0, 1), round(x0, 1), round(x1, 1), t))

measured.sort()
mnorm = {}
for y, x0, x1, t in measured:
    mnorm[t.replace(' ', '')] = round(x1 - x0, 2)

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

print("%-26s %8s %8s %7s" % ("文本", "实测", "hmtx", "差"))
diffs = []
for txt, bold in items:
    real = mnorm.get(txt.replace(' ', ''))
    pred = hmtx_width(txt, bold)
    if real is None:
        print("%-26s %8s %8.2f   MISSING" % (txt, "-", pred))
        continue
    d = real - pred
    diffs.append((d, txt, bold))
    print("%-26s %8.2f %8.2f %+7.2f" % (txt, real, pred, d))

print()
print("== 差值统计 ==")
ds = [d for d, t, b in diffs]
print("max diff %+.2f | min diff %+.2f" % (max(ds), min(ds)))
big = [x for x in diffs if abs(x[0]) > 0.5]
print("超过 0.5pt 的项:")
for d, t, b in sorted(big, key=lambda x: -abs(x[0])):
    print("   %+6.2f  %s %s" % (d, "[B]" if b else "   ", t))
