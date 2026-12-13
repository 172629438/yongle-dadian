# -*- coding: utf-8 -*-
"""corrector.py — 在原 pptx 上矫正点位（颜色/样式不动，只挪位置+必要时延伸数轴）。
用法: python corrector.py 源.pptx config.json 输出.pptx
config 结构:
{
  "axes":{"x":{"min":0,"max":90},"y":{"min":560,"max":710}},
  "points":[{"name":"隆基 国标261","price":645,"sales":50,"ours":true},
            {"name":"东方日升 SU261C125LM","price":580,"sales":35,"ours":false}]
}
"""
import sys, json
from pptx import Presentation
from pptx.util import Emu
from pptx.enum.shapes import MSO_SHAPE_TYPE

def find_point_shapes(slide,name):
    # 找包含 name 的文本框
    labels=[sh for sh in slide.shapes if sh.has_text_frame and name in sh.text_frame.text]
    if not labels: return None,None
    label=labels[0]
    lc=(Emu(label.left).inches+Emu(label.width).inches/2, Emu(label.top).inches+Emu(label.height).inches/2)
    # 找最接近的圆点(autoshape, 宽 0.25~0.55)
    best=None; bd=1e9
    for sh in slide.shapes:
        if sh.shape_type==MSO_SHAPE_TYPE.AUTO_SHAPE:
            w=Emu(sh.width).inches
            if 0.24<w<0.56:
                c=(Emu(sh.left).inches+w/2, Emu(sh.top).inches+Emu(sh.height).inches/2)
                d=abs(c[0]-lc[0])+abs(c[1]-lc[1])
                if d<bd: bd=d; best=sh
    return label,best

def main(src,cfgjson,out):
    cfg=json.load(open(cfgjson,encoding="utf-8")); ax=cfg["axes"]
    p=Presentation(src)
    XL,XR,YT,YB=1.0,9.5,1.6,6.5
    smn,smx=ax["x"]["min"],ax["x"]["max"]; pmn,pmx=ax["y"]["min"],ax["y"]["max"]
    def px(v): return XL+(v-smn)/(smx-smn)*(XR-XL)
    def py(v): return YB-(v-pmn)/(pmx-pmn)*(YB-YT)
    moved=0
    for si,sl in enumerate(p.slides):
        for pt in cfg["points"]:
            lab,oval=find_point_shapes(sl,pt["name"])
            if oval is None: continue
            tx,ty=px(pt["sales"]),py(pt["price"])
            ow=Emu(oval.width).inches
            if pt.get("ours"):
                oval.left=Emu(int((tx-ow/2)*914400)); oval.top=Emu(int((ty-ow/2)*914400))
            else:
                oval.left=Emu(int((tx-ow/2)*914400)); oval.top=Emu(int((ty-ow/2)*914400))
            if lab is not None:
                # 每款 label 对齐：我们圆点左/上，竞品点右上
                dx,dy=(-0.2,0.05) if pt.get("ours") else (0.22,-0.08)
                lab.left=Emu(int((tx+dx)*914400)); lab.top=Emu(int((ty+dy)*914400))
            moved+=1
    p.save(out); print(f"corrected {moved} points ->",out)

if __name__=="__main__":
    main(sys.argv[1],sys.argv[2],sys.argv[3])
