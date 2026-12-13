# -*- coding: utf-8 -*-
"""build_matrix.py — 一页式「竞品参数对比矩阵」（隆基列+3竞品、关键参数、色带、预留产品图）。
红商务浅色主题，和数轴图一致。用法: python build_matrix.py
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
import json, sys

def C(x): return RGBColor(int(str(x)[0:2],16),int(str(x)[2:4],16),int(str(x)[4:6],16))
RED=C("E60012"); TXT=C("1F2430"); MUT=C("5F5F5F"); GRN=C("1D9A5B"); ORG=C("E07A22")
BORDER=C("DCE3EA"); HL=C("FBF1F1"); GRAY=C("6B7280"); FONT="Arial"

def _ea(r,fn):
    rPr=r._r.get_or_add_rPr(); ea=rPr.find(qn('a:ea'))
    if ea is None: ea=rPr.makeelement(qn('a:ea'),{}); rPr.append(ea)
    ea.set('typeface',fn)
def txt(sl,x,y,w,h,text,size,color,bold=False,align=PP_ALIGN.LEFT,anchor=MSO_ANCHOR.TOP):
    b=sl.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=b.text_frame
    tf.word_wrap=True; tf.vertical_anchor=anchor
    tf.margin_left=0;tf.margin_right=0;tf.margin_top=0;tf.margin_bottom=0
    p=tf.paragraphs[0]; p.alignment=align; r=p.add_run(); r.text=text
    r.font.size=Pt(size); r.font.bold=bold; r.font.color.rgb=color; r.font.name=FONT; _ea(r,FONT)
    return b
def rect(sl,x,y,w,h,fill,line=None,lw=0.75,shape=MSO_SHAPE.RECTANGLE,radius=None):
    sh=sl.shapes.add_shape(shape,Inches(x),Inches(y),Inches(w),Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb=fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb=line; sh.line.width=Pt(lw)
    sh.shadow.inherit=False
    if radius is not None:
        try: sh.adjustments[0]=radius
        except Exception: pass
    return sh
def rrect(sl,x,y,w,h,fill,line=None,lw=0.75,radius=0.1):
    return rect(sl,x,y,w,h,fill,line,lw,MSO_SHAPE.ROUNDED_RECTANGLE,radius)

def build(prs, mkt, idx):
    sl=prs.slides.add_slide(prs.slide_layouts[6])
    rect(sl,0.0,0.45,0.16,0.51,RED)
    txt(sl,0.27,0.43,12.6,0.5,mkt["title"],19,TXT,True)
    txt(sl,0.87,0.92,11.7,0.22,mkt["sub"],11,MUT)
    cols=mkt["products"]; n=len(cols); bw=2.3; gap=0.15; x0=3.2; y0=1.35; ih=1.7
    # 产品图槽位 + 产品名
    for i,prod in enumerate(cols):
        x=x0+i*(bw+gap)
        rrect(sl,x,y0,bw,ih,C("FFFFFF"),BORDER,1.0,radius=0.08)
        txt(sl,x,y0+ih*0.4,bw,0.5,"【产品图】",10,MUT,align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
        txt(sl,x,y0+ih+0.05,bw,0.3,prod["name"],10.5,RED if i==0 else TXT,bold=True,align=PP_ALIGN.CENTER)
        if i==0:
            rect(sl,x-0.06,y0-0.06,bw+0.12,ih+0.12,None,RED,1.5)
    # 参数矩阵：左=参数名，4列=产品（与图槽对齐）
    my0=3.75; rowh=0.43
    rows=mkt["params"]
    for ri,row in enumerate(rows):
        yy=my0+ri*rowh
        rect(sl,0.7,yy,2.4,rowh-0.04,C("F7F9FB"))
        txt(sl,0.78,yy+0.08,2.3,rowh-0.1,row["name"],9.5,TXT,bold=True)
        for ci,val in enumerate(row["vals"]):
            x=x0+ci*(bw+gap)
            mk=row["marks"][ci] if ci>0 else "ref"
            bg=C("FFFFFF")
            if mk=="up": bg=GRN
            elif mk=="down": bg=ORG
            rect(sl,x,yy,bw,rowh-0.04,bg)
            col=C("FFFFFF") if mk in ("up","down") else (RED if ci==0 else TXT)
            txt(sl,x+0.06,yy+0.08,bw-0.12,rowh-0.1,val,9,col,bold=(ci==0 or mk in("up","down")),align=PP_ALIGN.CENTER)
    yend=my0+len(rows)*rowh+0.12
    txt(sl,0.7,yend,12.0,0.4,mkt["takeaway"],10.5,RED,bold=True)
    txt(sl,0.7,yend+0.32,12.0,0.4,mkt["gap"],9,MUT)
    txt(sl,12.5,7.05,0.5,0.3,str(idx),9,MUT,align=PP_ALIGN.RIGHT)
    return sl

# 欧洲数据：隆基 Hi-Mo One Pro / 阳光 ST255CS / 禾迈 HoyUltra2 / 德业 Deye
EU={
 "title":"欧洲 · 267 系列竞品参数对比（关键参数）",
 "sub":"横向对比：隆基 vs 阳光(标杆) vs 禾迈 / 德业(知名) — 绿=隆基领先  橙=隆基差距  白=持平",
 "products":[{"name":"隆基 261 MONA"},{"name":"阳光 ST255CS-2H"},{"name":"禾迈 HoyUltra 2"},{"name":"德业 Deye"}],
 "params":[
   {"name":"额定容量 kWh","vals":["261","257","261","112-241"],"marks":["ref","tie","tie","up"]},
   {"name":"PCS 功率 kW","vals":["125/250","125","125","30-125"],"marks":["ref","tie","tie","up"]},
   {"name":"系统效率 RTE","vals":["≥90.3%",">90%","≈88-90%","0.9"],"marks":["ref","tie","up","up"]},
   {"name":"循环寿命","vals":["8000","8000","—","6000-8000"],"marks":["ref","tie","tie","up"]},
   {"name":"防护等级","vals":["IP55","IP55","IP55","IP55"],"marks":["ref","tie","tie","tie"]},
   {"name":"防腐等级","vals":["C4(选C5)","C4(选C5)","C4","C4-M"],"marks":["ref","tie","up","up"]},
   {"name":"构网/离网","vals":["支持(选配)","构网","离网","—"],"marks":["ref","down","up","up"]},
   {"name":"认证","vals":["IEC/UL","IEC/UL","IEC","IEC/CE"],"marks":["ref","tie","tie","tie"]},
 ],
 "takeaway":"隆基与 阳光 同档（仅 构网 略逊）；关键参数 全面领先或持平于 禾迈/德业。",
 "gap":"差距：阳光 构网型更成熟；我们 噪音 66.9dB 略高。优势：PCS 125/250kW 更高、光储一体化生态。", 
}
def main():
    prs=Presentation(); prs.slide_width=Inches(13.33); prs.slide_height=Inches(7.5)
    build(prs,EU,1)
    prs.save(r"./隆基261系列_竞品矩阵_欧洲.pptx"); print("saved")
if __name__=="__main__": main()
