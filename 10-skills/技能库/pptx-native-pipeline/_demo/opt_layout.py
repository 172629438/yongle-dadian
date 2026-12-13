# -*- coding: utf-8 -*-
"""优化 261 对标两页布局（不改主题色）：重绘 slide2(国内)/slide3(海外)。
用文件里 red 主题：品牌红 E60012、竞品 E39696/8E1C1C、面板 FBF1F1；轴扩展盖住全部数据；标签分散；图例加宽。
"""
import sys; sys.path.insert(0, r"C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline")
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

SRC=r"C:\Users\LENOVO\.hanako\session-files\4c5201288c4bd81195ec179c\工商业储能产品价格会议_mti1c22q_c1d4680f.pptx"
OUT=r"./工商业储能产品价格会议_布局优化.pptx"
def C(x):
    x=str(x).lstrip('#'); return RGBColor(int(x[0:2],16),int(x[2:4],16),int(x[4:6],16))
RED=C("E60012"); DK=C("9E1B1B"); COMP=C("E39696"); COMPC=C("8E1C1C"); PANEL=C("FBF1F1")
TXT=C("1F1F1F"); MUT=C("5F5F5F"); LINE=C("E0E0E0"); AX=C("9E1B1B"); FONT="Arial"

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
    sh.fill.solid(); sh.fill.fore_color.rgb=fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb=line; sh.line.width=Pt(lw)
    sh.shadow.inherit=False
    if radius is not None:
        try: sh.adjustments[0]=radius
        except Exception: pass
    return sh
def rrect(sl,x,y,w,h,fill,line=None,lw=0.75,radius=0.12):
    return rect(sl,x,y,w,h,fill,line,lw,MSO_SHAPE.ROUNDED_RECTANGLE,radius)
def oval(sl,cx,cy,d,fill,line=None,lw=1.0):
    sh=sl.shapes.add_shape(MSO_SHAPE.OVAL,Inches(cx-d/2),Inches(cy-d/2),Inches(d),Inches(d))
    sh.fill.solid(); sh.fill.fore_color.rgb=fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb=line; sh.line.width=Pt(lw)
    sh.shadow.inherit=False; return sh
def line(sl,x1,y1,x2,y2,color,w=0.75,dash=None):
    ln=sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2))
    ln.line.color.rgb=color; ln.line.width=Pt(w)
    if dash:
        el=ln.line._get_or_add_ln(); d=el.makeelement(qn('a:prstDash'),{'val':dash}); el.append(d)
    ln.shadow.inherit=False; return ln

def clear(sl):
    for sh in list(sl.shapes):
        sh._element.getparent().remove(sh._element)

def chart(sl, cfg, title, sub, ix):
    # 标题
    rect(sl,0.0,0.45,0.16,0.51,RED)
    txt(sl,0.27,0.45,12.6,0.5,title,21,TXT,True)
    txt(sl,0.87,0.9,11.7,0.22,sub,12,MUT)
    rrect(sl,0.6,1.3,9.5,5.55,C("FFFFFF"),radius=0.02)
    XL,XR,YT,YB=1.0,9.5,1.6,6.5
    pmn,pmx=cfg["pmin"],cfg["pmax"]; smn,smx=cfg["smin"],cfg["smax"]
    def px(sa): return XL+(sa-smn)/(smx-smn)*(XR-XL)
    def py(pr): return YB-(pr-pmn)/(pmx-pmn)*(YB-YT)
    # 价格网格+刻度
    for v in cfg["pticks"]:
        yy=py(v); line(sl,XL,yy,XR,yy,LINE,0.75)
        txt(sl,XL-0.5,yy-0.08,0.45,0.18,str(v),9.5,MUT,align=PP_ALIGN.RIGHT)
    for v in cfg["sticks"]:
        xx=px(v); line(sl,xx,YT,xx,YB,LINE,0.75)
        txt(sl,xx-0.35,YB+0.06,0.7,0.2,str(v),9.5,MUT,align=PP_ALIGN.CENTER)
    line(sl,XL,YB,XR,YB,AX,1.5); line(sl,XL,YT,XL,YB,AX,1.5)
    txt(sl,XR-2.0,YB+0.06,2.0,0.2,cfg["xaxis"],10.5,MUT,align=PP_ALIGN.RIGHT)
    txt(sl,XL-0.62,YT-0.3,0.6,0.2,cfg["yaxis"],10,MUT)
    # 成本线（横虚线，独立小标签放图最右空白，避开点标签）
    for scen,val in cfg["cost"].items():
        cc=py(val); col=COMPC if scen=="C" else COMP
        line(sl,XL,cc,XR,cc,col,1.2,dash="dash")
        lbl=cfg["clabel"][scen]
        txt(sl,8.15,cc-0.28,1.8,0.24,lbl,9.5,col,bold=True,align=PP_ALIGN.RIGHT)
    # 点位
    for name,price,sales,isOurs,scen in cfg["points"]:
        cx,cy=px(sales),py(price)
        if isOurs:
            oval(sl,cx,cy,0.38,RED); oval(sl,cx,cy,0.22,C("FFFFFF"))
            txt(sl,cx-0.19,cy-0.17,0.38,0.34,"隆",9,RED,bold=True,align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
            _dx,_dy=cfg.get("ourlab",{}).get(name,(0.34,-0.14))
            txt(sl,cx+_dx,cy+_dy,3.0,0.34,name,10.5,DK,bold=True)
            txt(sl,cx+_dx,cy+_dy+0.36,3.0,0.34,cfg["pv"](price)+" · "+f"{sales}台 · GP "+str(cfg["gpmap"][name])+"%",10,MUT)
        else:
            oval(sl,cx,cy,0.3,COMPC if scen=="C" else COMP)
            _ldx,_ldy=cfg.get("clab",{}).get(name,(0.22,-0.12))
            if name in cfg.get("left",[]):
                txt(sl,cx-0.24-2.8,cy-0.12,2.8,0.34,name+"  "+cfg["pv"](price)+" · "+f"{sales}台",10,COMPC if scen=="C" else DK,align=PP_ALIGN.RIGHT)
            else:
                txt(sl,cx+_ldx,cy+_ldy,2.9,0.34,name+"  "+cfg["pv"](price)+" · "+f"{sales}台",10,COMPC if scen=="C" else DK)
    # 图例（加宽）
    rrect(sl,10.2,1.3,2.55,5.55,PANEL,radius=0.02)
    txt(sl,10.4,1.5,2.1,0.28,"对标场景",12,TXT,True)
    ly=2.0
    oval(sl,10.45,ly+0.1,0.2,RED); txt(sl,10.8,ly,1.9,0.2,cfg["legour"][0],10,TXT,True)
    txt(sl,10.8,ly+0.22,1.95,0.2,cfg["legour"][1],8,MUT); ly+=0.62
    for code,lab,sub2 in cfg["legend"]:
        oval(sl,10.45,ly+0.1,0.2,COMPC if code=="C" else COMP)
        txt(sl,10.8,ly,1.9,0.2,lab,10,TXT,True)
        txt(sl,10.8,ly+0.24,2.0,0.22,sub2,10,MUT); ly+=0.62
    txt(sl,10.3,4.6,2.4,1.4,"定价逻辑：\n"+cfg["logic"],9,MUT,align=PP_ALIGN.LEFT)
    txt(sl,12.81,7.08,0.3,0.3,str(ix),9,MUT)

def redraw_slide2(sl):
    clear(sl)
    chart(sl,{
      "pmin":560,"pmax":710,"smin":0,"smax":90,
      "pticks":[580,600,620,640,660,680,700],"sticks":[15,30,45,60,75],
      "xaxis":"月 销（台/月）→","yaxis":"价格↑",
      "cost":{"A":610},"clabel":{"A":"国标261成本线 ￥610"},
      "points":[("隆基 国标261",645,50,True,"A"),
                ("阳光 ST255CS-2H",690,80,False,"A"),
                ("奇点 eBlock-261",610,55,False,"A"),
                ("天合 Potentia 261",620,45,False,"A"),
                ("东方日升 SU261C125LM",580,35,False,"A"),
                ("晶澳 JAPlanet 261",580,6,False,"A")],
      "ourlab":{"隆基 国标261":(-1.4,-0.05)},"gpmap":{"隆基 国标261":5},"left":["阳光 ST255CS-2H"],"pv":lambda p:f"￥{p}/kWh",
      "legour":("隆基 261","国标261"),
      "legend":[("A","竞品 · 同档","阳光/奇点/天合/东方日升/晶澳")],
      "logic":"国标261(645) 略低于阳光(690)、高于其他(580-620)；GP5%。",
    },"竞对信息 · 261系列对标定位（国内 · ￥/kWh）",
      "横轴 = 月销量（台/月，越右越多）  纵轴 = 价格（￥/kWh） · 国标261 定价 645￥/kWh，GP 5%",7)

def redraw_slide3(sl):
    clear(sl)
    chart(sl,{
      "pmin":78,"pmax":152,"smin":0,"smax":205,
      "pticks":[90,100,110,120,130,140,150],"sticks":[50,100,150,200],
      "xaxis":"月 销（台/月）→","yaxis":"价格↑",
      "cost":{"A":85,"C":125},"clabel":{"A":"MONA成本线 €85","C":"满配成本线 €125"},
      "points":[("隆基 261 MONA",108,60,True,"A"),
                ("隆基 PRO 满配 AC+DC",145,20,True,"C"),
                ("阳光 ST255CS-2H",110,80,False,"A"),
                ("FOX G-MAX",105,200,False,"A"),
                ("FOX G-MAX-PLUS",122,50,False,"C"),
                ("晶澳 JAPlanet 261",100,100,False,"A")],
      "ourlab":{"隆基 261 MONA":(-0.2,0.55),"隆基 PRO 满配 AC+DC":(0.5,-0.12)},
      "gpmap":{"隆基 261 MONA":22,"隆基 PRO 满配 AC+DC":15},"left":["FOX G-MAX"],"pv":lambda p:f"€{p}/kWh",
      "legour":("隆基 261 系列","MONA / 满配"),
      "legend":[("A","MONA 组 − 竞品","阳光/麦田/晶澳"),("C","满配组 − 竞品","麦田 FOX G-MAX-PLUS")],
      "logic":"MONA(108)贴阳光、满配(145)更高；FOX(105)/晶澳(100)低于隆基。",
    },"竞对信息 · 261系列对标定位（海外 · €/kWh）",
      "横轴 = 月销量（台/月，越右越多）  纵轴 = 价格（€/kWh） · MONA 108 / 满配 145，GP 22% / 15%",6)

def main():
    prs=Presentation(SRC)
    redraw_slide2(prs.slides[1])
    redraw_slide3(prs.slides[2])
    prs.save(OUT); print("saved",OUT)

if __name__=="__main__": main()
