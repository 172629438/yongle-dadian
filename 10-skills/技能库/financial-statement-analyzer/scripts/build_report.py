# -*- coding: utf-8 -*-
"""
月度财务数据分析报告生成器（financial-statement-analyzer v2.0 配套脚本）

前置条件（务必先做）：
  1) 已完成 Phase 0 口径判定 —— 确认利润表"本期金额"是本年累计还是单月数
  2) 已用 scripts/probe_docx_format.py 量出范本的真实格式参数（本脚本内置聚之凯范本实测值）
  3) 已用 scripts/verify_docx_numbers.py 验证过全部数字

改哪里：只改下面「内容数据块」——T1/T2/T3（表格）、NOTE（注）、P1..P11（段落）、DOC_TITLE 与 PAGES。
格式部分（字体/字号/列宽/边框/容器清理）不要动，除非范本换了。

换范本时至少核对：FONT、标题与章节字号、COL_W 列宽分配、sectPr 版心宽度（版心 = 页宽 − 左右边距）。
"""
import shutil, os, zipfile, re, io, datetime

TPL = r"%HANAKO%\uploads\聚之凯2026年5月财务数据分析报告_mu58p9dn_90f3f391.docx"
OUT = r"D:\DS work\聚之凯2026年8月财务数据分析报告.docx"
FONT = "微软雅黑"

# ============ 内容数据块（示例 = 聚之凯 2026年8月；换月份只替换这一整块） ============
# 列宽分配依据：所见文字实测宽度(pt) × 20 + 216 = 所需 twips，且四列合计必须 == 版心 8640
# 表1 1200/2500/2700/2240   表2 2160×4   表3 1100/2010/3020/2510
T1 = [
    ["项目", "本期（2026年1-8月）", "上期（2025年1-8月）", "变动幅度"],
    ["营业收入", "4,401,739.02", "3,639,434.98", "+20.95%"],
    ["净利润", "-799,992.79", "-451,640.40", "亏损扩大77.13%"],
    ["资产总计", "6,693,695.16", "6,476,867.84（年初）", "+3.35%"],
    ["负债合计", "3,221,635.33", "2,204,815.22（年初）", "+46.12%"],
]
T2 = [
    ["费用项目", "2026年1-8月", "2025年1-8月", "变动幅度"],
    ["销售费用", "57,372.98", "38,815.10", "+47.81%"],
    ["管理费用", "901,490.53", "817,134.76", "+10.32%"],
    ["研发费用", "0.00", "1,373.26", "-100.00%"],
    ["财务费用", "196,267.99", "32,669.68", "+500.76%"],
]
T3 = [
    ["项目", "2026年8月31日", "2025年12月31日（年初）", "变动分析"],
    ["应收账款", "1,906,335.14", "2,335,232.63", "下降18.37%，转为票据"],
    ["应收票据", "358,703.96", "0.00", "大量收入以票据回款"],
    ["应付账款", "301,317.97", "380,174.37", "供应商资金占用减少"],
]

NOTE = ("注：资产负债表的“上期”为“上年年末余额”（2025年12月31日），即资产总计、负债合计按本期末与"
        "上年年末两个时点的余额对比；利润表中的“本期金额”为年初至本期末的累计数，“上期金额”为上年同期"
        "累计数（2025年1-8月）。变动幅度据此计算。")
P1 = ("2026年1-8月，公司累计营业收入440.17万元，同比增长20.95%，收入规模继续扩大，但增速较1-5月的"
      "47.92%明显回落。净利润为-80.00万元，较上年同期亏损45.16万元扩大77.13%。以5月末数据推算，"
      "1-5月累计亏损26.00万元，而6-8月三个月新增亏损54.00万元，单季亏损额已超过前五个月累计亏损的两倍，"
      "经营基本面由“亏损收窄”转为“亏损加速扩大”。")
P2 = ("资产总额较年初增长3.35%（增加21.68万元），其中流动资产合计增加47.70万元，非流动资产合计减少"
      "26.01万元；负债合计较年初增长46.12%（增加101.68万元），全部来自流动负债的增加。所有者权益由年初"
      "427.21万元降至347.21万元（-80.00万元），资产负债率由34.04%升至48.13%，流动比率由1.98降至1.46，"
      "偿债与流动性缓冲同步收窄。资产端增量主要来自存货（+33.90万元）、应收票据（+35.87万元）和货币资金"
      "（+27.36万元）；负债端增量几乎全部来自其他应付款（+118.75万元）。实收资本仍为725.00万元，年内未"
      "发生变化，新增资金全部来自往来款而非股东资本投入。")
P3 = ("2026年1-8月，公司营业收入同比增长20.95%，但营业成本增长26.23%，快于收入增速，毛利被压缩；"
      "叠加财务费用大幅攀升，亏损同比扩大，“增收不增利”特征明显。净利率由上年同期的-12.41%降至-18.17%。")
F1 = "本期毛利 = 营业收入 - 营业成本 = 4,401,739.02 - 4,033,668.02 = 368,071.00元"
F2 = "毛利率 = 368,071.00 / 4,401,739.02 ≈ 8.36%"
P4 = ("上年同期毛利 = 3,639,434.98 - 3,195,427.52 = 444,007.46元（毛利率12.20%）。本期毛利额同比下降"
      "17.10%，毛利率同比下降3.84个百分点。收入增长21%、毛利反而减少7.59万元，说明成本端的压力已经"
      "超过收入端的改善幅度，单纯扩大规模并不能改善盈利。")
P5 = ("销售费用：同比增长47.81%，明显快于收入增速，每百元收入的销售费用由1.07元升至1.30元，"
      "费用投放效率下降，需关注投入产出比。")
P7 = ("财务费用：由3.27万元增至19.63万元（+500.76%），其中利息费用19.39万元（上年同期3.16万元，"
      "+513.50%）。经拆分，本期亏损扩大的34.84万元中，财务费用增加贡献16.36万元（占47.0%），管理费用"
      "增加贡献8.44万元（占24.2%），毛利减少贡献7.59万元（占21.8%）——财务费用是本期利润恶化的首要"
      "因素，且属于刚性支出，短期内不会自行消失。")
P8 = ("应收账款延续“假性改善”形态：8月末应收账款190.63万元，较年初233.52万元下降42.89万元（-18.37%），"
      "单看数字像是回款显著改善；但同期应收票据35.87万元，票据新增额相当于应收账款下降额的83.6%，二者"
      "合计226.50万元，较年初仅下降3.01%。这意味着应收账款账面的下降绝大部分并非现金回款，而是转化为"
      "票据——应收形态由“账面挂账”变为“票据持握”，流动性并未实质性改善。若再把存货纳入考量，存货由"
      "141.18万元增至175.08万元（+24.01%），存货与应收合计401.58万元，较年初反而增加26.88万元（+7.17%），"
      "营运资金占用不减反增。公司宜将收到的票据用于背书转让以支付供应商欠款，而非持有至到期变现。")
P9 = ("应付账款由年初38.02万元降至30.13万元（-20.74%），公司仍在以现金偿还供应商欠款；同期其他应付款"
      "由124.16万元增至242.91万元（+95.64%，增加118.75万元）。结合财务费用与利息费用的激增，公司周转"
      "资金对往来款的依赖持续加深，利息负担已由“零星”转为“刚性”，筹资活动仍是维持运营的主要资金来源。")
P10 = ("预收款项：45.24万元自年初至8月末余额未发生变动，占流动负债的14.0%，长期挂账未见结转，"
       "建议核实其对应订单的执行进度与收入确认情况。")
P11 = ("税金及附加：由0.62万元增至1.29万元（+107.41%），增速远快于收入，但绝对额较小，对利润影响有限。"
       "研发费用：本期为0（上年同期0.14万元）。")
# 负值科目提示（异常项必写，不要漏）
P12 = ("另需说明：长期应付款期末余额为-2,332.09元，年初为72,814.19元，出现负值属异常挂账，"
       "建议核实对应科目的列报与结转。")
DOC_TITLE = "聚之凯2026年8月财务数据分析报告"
PAGES = 4   # 渲染实测页数，随内容变动需同步更新

from docx import Document
from docx.shared import Pt, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

shutil.copyfile(TPL, OUT)
doc = Document(OUT)
body = doc.element.body
sectPr = body.find(qn('w:sectPr'))
for child in list(body):
    if child is not sectPr:
        body.remove(child)

def style_run(run, size_pt, bold=False, sz_cs=False):
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia'):
        rf.set(qn(a), FONT)
    b = rpr.find(qn('w:b'))
    if bold:
        if b is None:
            rpr.append(OxmlElement('w:b'))
    elif b is not None:
        rpr.remove(b)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(int(round(size_pt * 2)))); rpr.append(sz)
    if sz_cs:
        szcs = OxmlElement('w:szCs'); szcs.set(qn('w:val'), str(int(round(size_pt * 2)))); rpr.append(szcs)

def add_par(text, size=10.5, bold=False, align=None, indent_chars=None, line=1.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    if line: pf.line_spacing = line
    if align is not None: p.alignment = align
    if indent_chars: pf.first_line_indent = Pt(size * indent_chars)
    style_run(p.add_run(text), size, bold)
    return p

def build_tblpr(table, total_w=None):
    tbl = table._tbl
    old = tbl.find(qn('w:tblPr'))
    tblPr = OxmlElement('w:tblPr')
    st = OxmlElement('w:tblStyle'); st.set(qn('w:val'), '32'); tblPr.append(st)
    w = OxmlElement('w:tblW')
    w.set(qn('w:w'), str(total_w) if total_w else '0')
    w.set(qn('w:type'), 'dxa' if total_w else 'auto')
    tblPr.append(w)
    jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center'); tblPr.append(jc)
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement('w:' + edge)
        e.set(qn('w:val'), 'single'); e.set(qn('w:color'), '000000')
        e.set(qn('w:sz'), '4'); e.set(qn('w:space'), '0')
        borders.append(e)
    tblPr.append(borders)
    layout = OxmlElement('w:tblLayout'); layout.set(qn('w:type'), 'autofit'); tblPr.append(layout)
    mar = OxmlElement('w:tblCellMar')
    for name, v in (('top', '0'), ('left', '108'), ('bottom', '0'), ('right', '108')):
        e = OxmlElement('w:' + name); e.set(qn('w:w'), v); e.set(qn('w:type'), 'dxa'); mar.append(e)
    tblPr.append(mar)
    tbl.replace(old, tblPr)

def add_table(rows, widths):
    t = doc.add_table(rows=0, cols=len(widths))
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        trPr = t.rows[-1]._tr.get_or_add_trPr()
        jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center'); trPr.append(jc)
        for ci, val in enumerate(row):
            cells[ci].width = Twips(widths[ci])
            p = cells[ci].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (ri == 0 or ci > 0) else WD_ALIGN_PARAGRAPH.LEFT
            style_run(p.add_run(val), 10.5, bold=(ri == 0), sz_cs=True)
    grid = t._tbl.find(qn('w:tblGrid'))
    for gc, w in zip(grid.findall(qn('w:gridCol')), widths):
        gc.set(qn('w:w'), str(w))
    build_tblpr(t, total_w=sum(widths) if sum(widths) != 8640 else None)
    return t

add_par(DOC_TITLE, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line=None)
add_par("一、整体经营", size=13, bold=True, line=None)
add_table(T1, [1200, 2500, 2700, 2240])
add_par("", line=None)
add_par(NOTE, indent_chars=2)
add_par(P1, indent_chars=2)
add_par(P2, indent_chars=2)
add_par(P12, indent_chars=2)
add_par("二、盈利能力分析", size=13, bold=True, line=None)
add_par(P3, indent_chars=2)
add_par(F1, bold=True)
add_par(F2, bold=True)
add_par(P4, indent_chars=2)
add_par("费用控制情况", bold=True)
add_table(T2, [2160, 2160, 2160, 2160])
add_par(P5, indent_chars=2)
add_par(P7, indent_chars=2)
add_par(P11, indent_chars=2)
add_par("三、营运能力分析", size=13, bold=True, line=None)
add_table(T3, [1100, 2010, 3020, 2510])
add_par("", line=None)
add_par(P8, indent_chars=2)
add_par(P10, indent_chars=2)
add_par(P9, indent_chars=2)
doc.save(OUT)

# ---------- 清理模板残留：缩略图 / 元数据 / WPS 痕迹 ----------
raw = zipfile.ZipFile(OUT)
parts = {n: raw.read(n) for n in raw.namelist() if not n.endswith('/')}
raw.close()

body_text = re.sub(r'<[^>]+>', '', parts['word/document.xml'].decode('utf-8'))
cjk = len(re.findall(r'[\u4e00-\u9fff]', body_text))
latin = len(re.findall(r'[A-Za-z0-9][A-Za-z0-9,.\-%]*', body_text))
chars = len(re.sub(r'\s', '', body_text))

now = datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')
parts['docProps/core.xml'] = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"'
    ' xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/"'
    ' xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
    '<dc:title>%s</dc:title>'
    '<dc:creator>苏州聚之凯传动科技有限公司</dc:creator>'
    '<cp:lastModifiedBy>苏州聚之凯传动科技有限公司</cp:lastModifiedBy>'
    '<dcterms:created xsi:type="dcterms:W3CDTF">%s</dcterms:created>'
    '<dcterms:modified xsi:type="dcterms:W3CDTF">%s</dcterms:modified>'
    '<cp:revision>1</cp:revision></cp:coreProperties>' % (DOC_TITLE, now, now)).encode('utf-8')

parts['docProps/app.xml'] = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"'
    ' xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
    '<Template>Normal.dotm</Template><Pages>%d</Pages><Words>%d</Words><Characters>%d</Characters>'
    '<Lines>0</Lines><Paragraphs>0</Paragraphs><ScaleCrop>false</ScaleCrop><LinksUpToDate>false</LinksUpToDate>'
    '<CharactersWithSpaces>%d</CharactersWithSpaces><DocSecurity>0</DocSecurity></Properties>'
    % (PAGES, cjk + latin, chars, chars)).encode('utf-8')

parts['docProps/custom.xml'] = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties"'
    ' xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"/>').encode('utf-8')

parts['_rels/.rels'] = re.sub(
    r'<Relationship Id="rId1" Type="[^"]*thumbnail" Target="docProps/thumbnail\.wmf"/>', '',
    parts['_rels/.rels'].decode('utf-8')).encode('utf-8')
# 主题东亚字体语言：中文文档应为 zh-CN（模板遗留为 ja-JP）
parts['word/settings.xml'] = parts['word/settings.xml'].decode('utf-8').replace(
    'w:eastAsia="ja-JP"', 'w:eastAsia="zh-CN"').encode('utf-8')
parts['[Content_Types].xml'] = re.sub(
    r'<Default Extension="wmf" ContentType="image/x-wmf"/>', '',
    parts['[Content_Types].xml'].decode('utf-8')).encode('utf-8')
parts.pop('docProps/thumbnail.wmf', None)

tmp = OUT + '.tmp'
with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
    for n, data in parts.items():
        z.writestr(n, data)
os.replace(tmp, OUT)
print("saved:", OUT, os.path.getsize(OUT), "bytes | 字数 %d" % (cjk + latin))
