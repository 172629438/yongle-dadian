# -*- coding: utf-8 -*-
"""fix2.py — 收尾：① pg4 L1/L2/L3 阶梯卡等宽等距+箭头对齐 ② 全表统一行高/列宽/字号。"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN

PATH=r"./工商业储能产品价格会议_布局优化.pptx"
prs=Presentation(PATH)

# ---------- ① pg4 阶梯卡等宽等距 ----------
sl=prs.slides[3]
def sh(i): return sl.shapes[i]
# 卡几何
W,H=3.9,1.28
pos={  # card_index -> (x,y)
  "L1":(0.40,0.95),"L2":(4.70,2.08),"L3":(9.00,3.21)
}
# 卡: 2,6,10 ; 标题:3,7,11 ; 副标:4,8,12 ; 正文:5,9,13
card_ids=[2,6,10]; title_ids=[3,7,11]; sub_ids=[4,8,12]; body_ids=[5,9,13]
dx,dy_t,d_sub,d_body=0.25,0.08,0.42,0.68
for i,(cid,tid,sid,bid) in enumerate(zip(card_ids,title_ids,sub_ids,body_ids)):
    x,y=list(pos.values())[i]
    sh(cid).left=Inches(x); sh(cid).top=Inches(y); sh(cid).width=Inches(W); sh(cid).height=Inches(H)
    sh(tid).left=Inches(x+dx); sh(tid).top=Inches(y+dy_t)
    sh(sid).left=Inches(x+dx); sh(sid).top=Inches(y+d_sub)
    sh(bid).left=Inches(x+dx); sh(bid).top=Inches(y+d_body); sh(bid).width=Inches(W-0.5)
# 箭头 14,15：卡间中心，等距
for i,aid in enumerate([14,15]):
    x1=list(pos.values())[i][0]+W
    x2=list(pos.values())[i+1][0]
    yc=list(pos.values())[i][1]+H/2
    sh(aid).left=Inches((x1+x2)/2-0.2); sh(aid).top=Inches(yc-0.2)
    x1=list(pos.values())[i][0]+W; x2=list(pos.values())[i+1][0]
    yc=list(pos.values())[i][1]+H/2
    sh(aid).left=Inches((x1+x2)/2-0.2); sh(aid).top=Inches(yc-0.2)

# ---------- ② 全表统一行高/列宽/字号 ----------
def uniform_table(tb):
    ncol=len(tb.columns); nrow=len(tb.rows)
    total_w=sum(__import__('pptx').util.Emu(c.width).inches for c in tb.columns)
    total_h=sum(__import__('pptx').util.Emu(r.height).inches for r in tb.rows)
    colw=total_w/ncol
    rowh=total_h/nrow
    # 统一列宽
    for c in tb.columns:
        c.width=Inches(colw)
    # 统一行高（取内容能容纳的最小，设平均）
    for r in tb.rows:
        r.height=Inches(min(0.42,rowh))
    # 统一字号：表头12，正文11
    for ri,row in enumerate(tb.rows):
        sz=12 if ri==0 else 11
        for cell in row.cells:
            for para in cell.text_frame.paragraphs:
                for run in para.runs:
                    run.font.size=Pt(sz)
    # 对齐：表头居中、正文左对齐(数字右对齐)
    for ri,row in enumerate(tb.rows):
        for cell in row.cells:
            for para in cell.text_frame.paragraphs:
                para.alignment=PP_ALIGN.CENTER if ri==0 else PP_ALIGN.LEFT

for s in prs.slides:
    for shape in s.shapes:
        if shape.shape_type==MSO_SHAPE_TYPE.TABLE:
            uniform_table(shape.table)

prs.save(PATH); print("saved",PATH)
