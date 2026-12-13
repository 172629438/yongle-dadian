# -*- coding: utf-8 -*-
"""theme_extract.py — 从源 pptx 抽取 design-token.json（配色/字号/字体），供 painter 使用。
用法: python theme_extract.py 源.pptx [输出.json]  (默认输出 design-token.json)
"""
import sys, json, collections
from pptx import Presentation
from pptx.enum.dml import MSO_FILL

def rgb(o):
    s=str(o); return s if not s.startswith('#') else s.lstrip('#')

def extract(src,out="design-token.json"):
    p=Presentation(src)
    fills=collections.Counter(); fonts=collections.Counter(); sizes=collections.Counter()
    panel="FFFFFF"; panel2="FBF1F1"; points=[]; accent=None
    def lum(x):
        x=str(x).lstrip('#'); r,g,b=int(x[0:2],16),int(x[2:4],16),int(x[4:6],16)
        return 0.299*r+0.587*g+0.114*b
    for sl in p.slides:
        for sh in sl.shapes:
            if sh.shape_type==1:
                try:
                    if sh.fill.type==MSO_FILL.SOLID:
                        c=rgb(sh.fill.fore_color.rgb)
                        fills[c]+=1
                        w=sh.width/914400
                        if w>2.0 and lum(c)>240: panel=c
                        elif 0.24<w<0.56 and c not in ("FFFFFF","FBF1F1"):
                            points.append(c)
                except Exception: pass
            if sh.has_text_frame:
                for para in sh.text_frame.paragraphs:
                    for r in para.runs:
                        try: fills[rgb(r.font.color.rgb)]+=0
                        except: pass
                        if r.font.name: fonts[r.font.name]+=1
                        if r.font.size: sizes[r.font.size.pt]+=0
    def top(cnt):
        return cnt.most_common(1)[0][0] if cnt else None
    # 点色按亮度升序：最深=品牌，次=竞品A，再次=竞品C
    uniq=[]
    for c in points:
        if c not in uniq: uniq.append(c)
    uniq.sort(key=lambda c: lum(c))
    brand=uniq[0] if len(uniq)>0 else "C00000"
    comp=uniq[1] if len(uniq)>1 else "E39696"
    comp2=uniq[2] if len(uniq)>2 else "8E1C1C"
    accent=min(uniq, key=lambda c: -lum(c)) if uniq else "E60012"
    # 若品牌偏白则回退最深的非白
    if lum(brand)>220 and len(uniq)>1: brand=uniq[1]; comp=uniq[0] if len(uniq)>1 else comp
    token={
        "bg":"FFFFFF",
        "panel":panel,
        "panel2":"FBF1F1",
        "brand":brand,
        "comp":comp,
        "comp2":comp2,
        "scA":comp, "scC":comp2,
        "accent":accent or "E60012",
        "font":top(fonts) or "Microsoft YaHei",
    }
    json.dump(token,open(out,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
    print("token ->",out, json.dumps(token,ensure_ascii=False))

if __name__=="__main__":
    src=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else "design-token.json"
    extract(src,out)
