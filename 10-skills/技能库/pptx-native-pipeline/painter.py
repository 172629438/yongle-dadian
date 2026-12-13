# -*- coding: utf-8 -*-
"""painter.py — 参数化原生可编辑 PPT 绘制器（X=销量/横, Y=价格/纵；吃 theme token）
用法: python painter.py config.json out.pptx
config 里 theme 可为 design-token.json 路径或内联颜色 dict。
"""
import json, sys, os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

def C(x):
    x=str(x).lstrip('#'); return RGBColor(int(x[0:2],16),int(x[2:4],16),int(x[4:6],16))

DEFAULT_THEME = {
    "bg":"FFFFFF","panel":"FFFFFF","panel2":"FBF1F1",
    "brand":"C00000","brand_dk":"9E1B1B","text":"1F1F1F","muted":"5F5F5F",
    "line":"E0E0E0","comp":"E39696","comp_dk":"9E1B1B","gp":"C00000",
    "scA":"E39696","scC":"8E1C1C","accent":"E60012","font":"Microsoft YaHei"
}
SW,SHH=13.333,7.5

def load_theme(cfg):
    th=dict(DEFAULT_THEME)
    t=cfg.get("theme")
    if isinstance(t,dict): th.update(t)
    elif isinstance(t,str) and os.path.exists(t): th.update(json.load(open(t,encoding="utf-8")))
    return th

def new_prs():
    p=Presentation(); p.slide_width=Inches(SW); p.slide_height=Inches(SHH); return p

def _ea(r,fn):
    rPr=r._r.get_or_add_rPr(); ea=rPr.find(qn('a:ea'))
    if ea is None: ea=rPr.makeelement(qn('a:ea'),{}); rPr.append(ea)
    ea.set('typeface',fn)

def txt(slide,x,y,w,h,paras,align=PP_ALIGN.LEFT,anchor=MSO_ANCHOR.TOP,ls=1.0,sa=0,th=None):
    b=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=b.text_frame
    tf.word_wrap=True; tf.vertical_anchor=anchor
    tf.margin_left=0; tf.margin_right=0; tf.margin_top=0; tf.margin_bottom=0
    for i,runs in enumerate(paras):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.alignment=align; p.line_spacing=ls; p.space_after=Pt(sa)
        for rd in runs:
            r=p.add_run(); r.text=rd["text"]; r.font.size=Pt(rd.get("size",12))
            r.font.bold=rd.get("bold",False); r.font.color.rgb=C(rd.get("color",th.get("text","1F1F1F")))
            r.font.name=th.get("font","Microsoft YaHei"); _ea(r,th.get("font","Microsoft YaHei"))
    return b

def rect(slide,x,y,w,h,fill,line=None,lw=0.75,shape=MSO_SHAPE.RECTANGLE,radius=None):
    sh=slide.shapes.add_shape(shape,Inches(x),Inches(y),Inches(w),Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb=C(fill)
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb=C(line); sh.line.width=Pt(lw)
    sh.shadow.inherit=False
    if radius is not None:
        try: sh.adjustments[0]=radius
        except Exception: pass
    return sh

def rrect(slide,x,y,w,h,fill,line=None,lw=0.75,radius=0.12):
    return rect(slide,x,y,w,h,fill,line,lw,MSO_SHAPE.ROUNDED_RECTANGLE,radius)

def oval(slide,cx,cy,d,fill,line=None,lw=1.0):
    sh=slide.shapes.add_shape(MSO_SHAPE.OVAL,Inches(cx-d/2),Inches(cy-d/2),Inches(d),Inches(d))
    sh.fill.solid(); sh.fill.fore_color.rgb=C(fill)
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb=C(line); sh.line.width=Pt(lw)
    sh.shadow.inherit=False; return sh

def line(slide,x1,y1,x2,y2,color,w=0.75,dash=None):
    ln=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2))
    ln.line.color.rgb=C(color); ln.line.width=Pt(w)
    if dash:
        el=ln.line._get_or_add_ln(); d=el.makeelement(qn('a:prstDash'),{'val':dash}); el.append(d)
    ln.shadow.inherit=False; return ln

def sc_color(th,code): return th.get("scA","E39696") if code=="A" else th.get("scC","8E1C1C")
def _f(spec,v):
    if callable(spec): return spec(v)
    if isinstance(spec,str):
        if "{}" in spec: return spec.format(v)
        return spec+str(v)
    return str(v)

def build(prs,cfg,th,ix):
    s=prs.slides.add_slide(prs.slide_layouts[6])
    rect(s,0.0,0.45,0.16,0.51,th.get("accent","E60012"))
    txt(s,0.27,0.45,12.6,0.5,[[{"text":cfg["title"],"size":21,"color":th.get("text","1F1F1F"),"bold":True}]],th=th)
    txt(s,0.87,0.9,11.7,0.22,[[{"text":cfg["sub"],"size":10.5,"color":th.get("muted","5F5F5F")}]],th=th)
    rrect(s,0.6,1.3,9.5,5.55,th.get("panel","FFFFFF"),radius=0.02)
    XL,XR,YT,YB=1.0,9.5,1.6,6.5
    ax=cfg["axes"]; xa=ax["x"]; ya=ax["y"]
    smn,smx=xa["min"],xa["max"]; pmn,pmx=ya["min"],ya["max"]
    def px(v): return XL+(v-smn)/(smx-smn)*(XR-XL)
    def py(v): return YB-(v-pmn)/(pmx-pmn)*(YB-YT)
    for v in ya["ticks"]:
        yy=py(v); line(s,XL,yy,XR,yy,th.get("line","E0E0E0"),0.75)
        txt(s,XL-0.5,yy-0.08,0.45,0.18,[[{"text":_f(ya.get("fmt",str),v),"size":8.5,"color":th.get("muted","5F5F5F")}]],align=PP_ALIGN.RIGHT,th=th)
    for v in xa["ticks"]:
        xx=px(v); line(s,xx,YT,xx,YB,th.get("line","E0E0E0"),0.75)
        txt(s,xx-0.35,YB+0.06,0.7,0.2,[[{"text":str(v),"size":8.5,"color":th.get("muted","5F5F5F")}]],align=PP_ALIGN.CENTER,th=th)
    line(s,XL,YB,XR,YB,th.get("comp_dk","9E1B1B"),1.5); line(s,XL,YT,XL,YB,th.get("comp_dk","9E1B1B"),1.5)
    txt(s,XR-2.0,YB+0.06,2.0,0.2,[[{"text":xa["label"],"size":9.5,"color":th.get("muted","5F5F5F")}]],align=PP_ALIGN.RIGHT,th=th)
    txt(s,XL-0.62,YT-0.3,0.6,0.2,[[{"text":ya["label"],"size":9,"color":th.get("muted","5F5F5F")}]],th=th)
    for scen,val in cfg.get("costmap",{}).items():
        col=sc_color(th,scen); cc=py(val)
        line(s,XL,cc,XR,cc,col,1.2,dash="dash")
        txt(s,XL+0.06,cc-0.24,2.6,0.2,[[{"text":cfg["clabel"][scen]+" "+_f(cfg["cfmt"],val),"size":8,"color":col,"bold":True}]],th=th)
    for name,val,sales,isOurs,scen in cfg["products"]:
        cx,cy=px(sales),py(val)
        if isOurs:
            oval(s,cx,cy,0.5,th.get("brand","C00000")); oval(s,cx,cy,0.32,th.get("bg","FFFFFF"))
            txt(s,cx-0.25,cy-0.22,0.5,0.44,[[{"text":"隆","size":11,"color":th.get("brand","C00000"),"bold":True}]],align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE,th=th)
        else:
            oval(s,cx,cy,0.3,sc_color(th,scen))
        gp=cfg.get("gpmap",{}).get(name); _dx,_dy=cfg.get("ourlab",{}).get(name,(0.22,-0.12))
        if isOurs:
            txt(s,cx+_dx,cy+_dy,2.25,0.5,
                [[{"text":name,"size":8.5,"color":th.get("brand_dk","9E1B1B"),"bold":True}],
                 [{"text":_f(cfg["pv"],val)+" · "+f"{sales}台","size":8,"color":th.get("muted","5F5F5F")}],
                 [{"text":f"GP 毛利 {gp}%","size":8,"color":th.get("gp","C00000"),"bold":True}]],ls=1.0,sa=0,th=th)
        else:
            txt(s,cx+0.22,cy-0.08,2.05,0.3,
                [[{"text":name+"  "+_f(cfg["pv"],val)+" · "+f"{sales}台","size":8,"color":th.get("comp_dk","9E1B1B")}]],th=th)
    rrect(s,10.2,1.3,2.55,5.55,th.get("panel2","FBF1F1"),radius=0.02)
    txt(s,10.4,1.5,2.1,0.28,[[{"text":"对标场景","size":12,"color":th.get("text","1F1F1F"),"bold":True}]],th=th)
    ly=2.0
    oval(s,10.45,ly+0.1,0.2,th.get("brand","C00000"))
    txt(s,10.8,ly,1.9,0.2,[[{"text":cfg["leg_our"][0],"size":10,"color":th.get("text","1F1F1F"),"bold":True}]],th=th)
    txt(s,10.8,ly+0.22,1.95,0.2,[[{"text":cfg["leg_our"][1],"size":8,"color":th.get("muted","5F5F5F")}]],th=th)
    ly+=0.62
    for code,lab,sub in cfg["legend"]:
        oval(s,10.45,ly+0.1,0.2,sc_color(th,code))
        txt(s,10.8,ly,1.9,0.2,[[{"text":lab,"size":10,"color":th.get("text","1F1F1F"),"bold":True}]],th=th)
        txt(s,10.8,ly+0.22,1.95,0.2,[[{"text":sub,"size":8,"color":th.get("muted","5F5F5F")}]],th=th)
        ly+=0.62
    txt(s,10.4,4.7,2.1,1.2,[[{"text":"定价逻辑：","size":9.5,"color":th.get("text","1F1F1F"),"bold":True}],
        [{"text":cfg["logic"],"size":8,"color":th.get("muted","5F5F5F")}]],ls=1.15,sa=2,th=th)
    txt(s,12.81,7.08,0.3,0.3,[[{"text":str(ix),"size":9,"color":th.get("muted","5F5F5F")}]],th=th)
    return s

def build_file(config_path,out_path):
    cfg=json.load(open(config_path,encoding="utf-8")); th=load_theme(cfg)
    prs=new_prs()
    if "slides" in cfg:
        for i,c in enumerate(cfg["slides"]): build(prs,c,th,i+1)
    else:
        build(prs,cfg,th,cfg.get("ix",1))
    prs.save(out_path); return out_path

if __name__=="__main__":
    cfg=sys.argv[1]; out=sys.argv[2]
    print("built",build_file(cfg,out))
