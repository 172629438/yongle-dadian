# -*- coding: utf-8 -*-
"""build_matrix2.py — 升级版一页式竞品参数矩阵（分组 + 产品图卡 + 柔和色带 + 尺寸/重量/噪音）。"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

def C(x): return RGBColor(int(str(x)[0:2],16),int(str(x)[2:4],16),int(str(x)[4:6],16))
RED=C("E60012"); DKRED=C("9E1B1B"); TXT=C("1F2430"); MUT=C("5F5F5F"); GRAY=C("8A93A3")
GRN=C("1D9A5B"); ORG=C("E07A22"); TIEG=C("5A6473"); BGD=C("F4F6F9"); BORDER=C("DCE3EA")
GRNBG=C("E7F5EC"); ORGBG=C("FCEFE2"); TIEBG=C("F2F4F7"); REDBG=C("FBF1F1"); FONT="Arial"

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
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb=fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb=line; sh.line.width=Pt(lw)
    sh.shadow.inherit=False
    if radius is not None:
        try: sh.adjustments[0]=radius
        except Exception: pass
    return sh
def rrect(sl,x,y,w,h,fill,line=None,lw=0.75,radius=0.10):
    return rect(sl,x,y,w,h,fill,line,lw,MSO_SHAPE.ROUNDED_RECTANGLE,radius)

def build(prs, mkt, idx):
    sl=prs.slides.add_slide(prs.slide_layouts[6])
    # 背景
    rect(sl,0,0,13.33,7.5,BGD)
    # 标题带
    rect(sl,0.0,0.42,0.16,0.52,RED)
    txt(sl,0.28,0.4,12.5,0.5,mkt["title"],19,TXT,True)
    txt(sl,0.88,0.9,11.8,0.24,mkt["sub"],11,MUT)
    cols=mkt["products"]; n=len(cols); bw=2.32; gap=0.14; x0=3.25; y0=1.28; ih=1.35
    # 产品图卡：虚线占位 + 产品名 + 红标(隆基)
    for i,prod in enumerate(cols):
        x=x0+i*(bw+gap)
        rrect(sl,x,y0,bw,ih,C("FFFFFF"),BORDER,1.0,radius=0.10)
        if i==0: rect(sl,x-0.05,y0-0.05,bw+0.1,ih+0.1,None,RED,1.6)  # 隆基红框
        # 虚线占位 + 相机图标 + 产品图
        rect(sl,x+0.14,y0+0.14,bw-0.28,ih-0.62,C("F7F9FB"),BORDER,0.75,MSO_SHAPE.ROUNDED_RECTANGLE,0.08)
        txt(sl,x+0.14,y0+0.5,bw-0.28,0.4,"📷 产品图",11,GRAY,align=PP_ALIGN.CENTER)
        # 产品名 + 红标
        tag=prod.get("tag","")
        txt(sl,x,y0+ih-0.44,bw,0.3,prod["name"],10.5,DKRED if i==0 else TXT,bold=True,align=PP_ALIGN.CENTER)
        if tag:
            rrect(sl,x+bw*0.5-0.42,y0+ih-0.72,0.84,0.24,RED,radius=0.5)
            txt(sl,x+bw*0.5-0.42,y0+ih-0.70,0.84,0.22,tag,8.5,C("FFFFFF"),bold=True,align=PP_ALIGN.CENTER)
    # 参数矩阵（分组）
    my0=2.78; rowh=0.265; gh=0.20
    groups=mkt["groups"]
    y=my0
    for gname,rows in groups:
        rect(sl,0.7,y,2.28,gh,None if False else C("EAEEF3"))
        txt(sl,0.8,y+0.05,2.1,0.22,gname,9.5,MUT,bold=True)
        rect(sl,3.0,y,10.0,gh,None if False else C("EAEEF3")) if False else None
        y+=gh
        for row in rows:
            yy=y
            rect(sl,0.7,yy,2.28,rowh-0.03,C("FFFFFF"))
            txt(sl,0.78,yy+0.04,2.2,rowh-0.1,row["name"],8.5,TXT,bold=True)
            for ci,val in enumerate(row["vals"]):
                x=x0+ci*(bw+gap)
                mk=row["marks"][ci] if ci>0 else "ref"
                if ci==0: bg=REDBG; col=DKRED; bold=True; mkstr=""
                elif mk=="up": bg=GRNBG; col=GRN; bold=True; mkstr="▲"
                elif mk=="down": bg=ORGBG; col=ORG; bold=True; mkstr="▼"
                else: bg=TIEBG; col=TIEG; bold=False; mkstr="＝"
                rrect(sl,x,yy,bw,rowh-0.03,bg,radius=0.06)
                txt(sl,x+0.05,yy+0.04,bw-0.1,rowh-0.1,(mkstr+" "+val) if mkstr else val,8,col,bold=bold,align=PP_ALIGN.CENTER)
            y+=rowh
    # 底部：结论
    yend=y+0.16
    txt(sl,0.7,yend,12.3,0.42,mkt["takeaway"],11,RED,bold=True)
    txt(sl,0.7,yend+0.34,12.3,0.42,mkt["gap"],9.5,MUT)
    # 图例
    txt(sl,0.7,yend-0.02,12.3,0.2,"图例：▲ 竞品领先（对手强）　▼ 竞品落后（对手弱）　＝ 同档/持平　（深红=隆基）",8.5,GRAY)
    txt(sl,12.4,7.05,0.5,0.3,str(idx),9,MUT,align=PP_ALIGN.RIGHT)
    return sl

EU={
 "title":"欧洲 · 261 系列竞品参数对比（关键参数）",
 "sub":"隆基 vs 阳光(标杆) vs 禾迈/德业(知名) —— ▲绿=竞品领先(对手强)　▼橙=竞品落后(对手弱)　＝同档",
 "products":[{"name":"隆基 261 MONA","tag":"隆基"},{"name":"阳光 ST255CS-2H","tag":"标杆"},
             {"name":"禾迈 HoyUltra 2","tag":"知名"},{"name":"德业 Deye","tag":"知名"}],
 "groups":[
   ("电性能",[
     {"name":"额定容量 kWh","vals":["261","257","261","112-241"],"marks":["ref","down","tie","down"]},
     {"name":"PCS 功率 kW","vals":["125/250","125","125","30-125"],"marks":["ref","down","down","down"]},
     {"name":"系统效率 RTE","vals":["≥90.3%",">90%","≈88-90%","≈90%"],"marks":["ref","tie","down","down"]}]),
   ("寿命",[
     {"name":"循环寿命","vals":["8000","8000","—","6000-8000"],"marks":["ref","tie","tie","down"]}]),
   ("安全防护",[
     {"name":"防护等级","vals":["IP55","IP55","IP55","IP55"],"marks":["ref","tie","tie","tie"]},
     {"name":"防腐等级","vals":["C4(选C5)","C4(选C5)","C4","C4-M"],"marks":["ref","tie","down","down"]}]),
   ("并网能力",[
     {"name":"构网/离网","vals":["支持(选配)","构网","离网","—"],"marks":["ref","up","down","down"]}]),
   ("外型/运行",[
     {"name":"尺寸 宽深高mm","vals":["1900×1600×2350","1400×1300×2300","1030×1400×2450","1100×1200×2300"],"marks":["ref","up","up","up"]},
     {"name":"重量 kg","vals":["4511","3100","<2700","2500"],"marks":["ref","up","up","up"]},
     {"name":"噪音 dB","vals":["66.9","≤65","70","≤65"],"marks":["ref","up","down","up"]}]),
 ],
 "takeaway":"隆基与阳光同档，仅构网、体积重量略逊；关键电性能领先或持平禾迈/德业。",
 "gap":"差距：更大更重更响(4511kg/66.9dB)、构网型不如阳光成熟。优势：PCS 125/250kW、261kWh、光储一体化生态。",
}
def main():
    prs=Presentation(); prs.slide_width=Inches(13.33); prs.slide_height=Inches(7.5)
    build(prs,EU,1)
    prs.save(r"./隆基261系列_竞品矩阵_欧洲V2.pptx"); print("saved")
if __name__=="__main__": main()
