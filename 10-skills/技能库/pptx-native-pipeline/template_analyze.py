# -*- coding: utf-8 -*-
"""template_analyze.py — 深度理解一份 PPT 的主题：配色、字体、母版/版式、每页背景、组件清点。
用法: python template_analyze.py 模板.pptx [profile.json]
输出 profile: {clrScheme, fontScheme, masters, layouts, slides:[{bg,type, pics, components}], reuse:{images, wordart}}
"""
import sys, os, json, zipfile, re, collections
import xml.etree.ElementTree as ET
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.dml import MSO_FILL

NS="{http://schemas.openxmlformats.org/drawingml/2006/main}"

def rgb_text(x):
    s=str(x).lstrip('#'); return s

def read_theme1(pptx):
    out={"colors":None,"major":None,"minor":None,"version":None}
    try:
        z=zipfile.ZipFile(pptx)
        names=[n for n in z.namelist() if n.startswith("ppt/theme/theme") and n.endswith(".xml")]
        if not names: return out
        root=ET.fromstring(z.read(names[0]))
        cs=root.find(".//"+NS+"clrScheme")
        if cs is not None:
            cols={}
            for ch in cs:
                tag=ch.tag.replace(NS,"")
                v=ch.find(NS+"sysClr")
                if v is None: v=ch.find(NS+"srgbClr")
                if v is not None:
                    val=v.get("val") or v.get("lastClr")
                    if val: cols[tag]=rgb_text(val)
            out["colors"]=cols
        fs=root.find(".//"+NS+"fontScheme")
        if fs is not None:
            major=fs.find(".//"+NS+"majorFont/"+NS+"latin"); minor=fs.find(".//"+NS+"minorFont/"+NS+"latin")
            out["major"]=major.get("typeface") if major is not None else None
            out["minor"]=minor.get("typeface") if minor is not None else None
            if not out["version"]: 
                m=re.search(r'<a:majorFont',''); pass
    except Exception as e:
        out["error"]=str(e)
    return out

def slide_bg(slide):
    try:
        f=slide.background.fill
        if f.type==MSO_FILL.SOLID: return {"type":"solid","color":rgb_text(f.fore_color.rgb)}
        if f.type==MSO_FILL.GRADIENT: return {"type":"gradient"}
    except Exception:
        pass
    return {"type":"none"}

def analyze(pptx, out="template_profile.json"):
    th=read_theme1(pptx)
    prs=Presentation(pptx)
    # 母版/版式
    masters=len(prs.slide_masters); layouts=len(prs.slide_layouts)
    slides=[]
    reuse={"images":[],"wordart":[],"tables":0,"charts":0,"groups":0}
    for idx,sl in enumerate(prs.slides):
        pics=0; dom=collections.Counter(); wa=0; comp={"table":0,"chart":0,"group":0}
        for sh in sl.shapes:
            if sh.shape_type==MSO_SHAPE_TYPE.PICTURE:
                pics+=1
                if len(reuse["images"])<12:
                    reuse["images"].append({"name":sh.name,"w":round(sh.width/914400,2),"h":round(sh.height/914400,2)})
            st=str(sh.shape_type)
            if sh.has_text_frame:
                for para in sh.text_frame.paragraphs:
                    for r in para.runs:
                        try: dom[str(r.font.color.rgb)]+=1
                        except: pass
            if sh.shape_type==MSO_SHAPE_TYPE.TABLE: comp["table"]+=1; reuse["tables"]+=1
            if sh.shape_type==MSO_SHAPE_TYPE.CHART: comp["chart"]+=1; reuse["charts"]+=1
            if sh.shape_type==MSO_SHAPE_TYPE.GROUP: comp["group"]+=1; reuse["groups"]+=1
            if "WordArt" in (sh._element.xml[:600]): wa+=1
        slides.append({"idx":idx+1,"bg":slide_bg(sl),"pics":pics,
                       "components":comp,"wordart":wa,
                       "colors":[c for c,_ in dom.most_common(5)]})
    if not reuse["wordart"] and wa: reuse["wordart"].append(wa)
    prof={"clrScheme":th.get("colors"),"fonts":[th.get("major"),th.get("minor")],
          "masters":masters,"layouts":layouts,"slides":slides,"reuse":reuse,
          "_note":"colors=dark1-6/accent1-6; slides每页bg/组件/主色 用于理解整份主题并复用"}
    json.dump(prof,open(out,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
    print("profile ->",out)
    print("  主题色:", json.dumps(prof["clrScheme"],ensure_ascii=False))
    print("  字体:", prof["fonts"], "| 母版:",masters,"| 版式:",layouts,"| 页数:",len(slides))
    print("  组件: 图片",len(reuse["images"]),"表格",reuse["tables"],"图表",reuse["charts"],"组",reuse["groups"])
    return prof

if __name__=="__main__":
    analyze(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else "template_profile.json")
