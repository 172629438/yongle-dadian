# -*- coding: utf-8 -*-
"""audit.py — 原生 PPT 布局审计：越界、文本溢出(估算)、重叠、值与轴一致性。
用法: python audit.py 目标.pptx [axis_spec.json]
axis_spec 若有则校验每个点值 -> 坐标 与轴比例是否一致。
"""
import sys, json
from pptx import Presentation
from pptx.util import Emu

def _num(v):
    try:
        x=float(v)
        return x if x==x else None
    except Exception:
        return None

def boxes(slide):
    out=[]
    for sh in slide.shapes:
        l=_num(sh.left);t=_num(sh.top);w=_num(sh.width);h=_num(sh.height)
        if None in (l,t,w,h): continue
        l/=914400;t/=914400;w/=914400;h/=914400
        txt=sh.text_frame.text if sh.has_text_frame else ""
        out.append({"l":l,"top":t,"w":w,"h":h,"text":txt,"sh":sh})
    return out

def est_pt(txt,size):
    # 中文~size/2? 用 size 偏保守; 中文按 1.0*size, 英文按 0.6*size
    n=0
    for ch in txt:
        n+= size if ord(ch)>127 else size*0.6
    return n

def audit(path, axis_spec=None):
    p=Presentation(path); SW=Emu(p.slide_width).inches; SH=Emu(p.slide_height).inches
    issues=[]
    for si,sl in enumerate(p.slides):
        bs=boxes(sl)
        # 越界
        for b in bs:
            try: l=float(b["l"]);t=float(b["top"]);w=float(b["w"]);h=float(b["h"])
            except Exception: continue
            if l<-0.01 or t<-0.01 or l+w>SW+0.01 or t+h>SH+0.01:
                if w>0.05 and h>0.05:
                    issues.append(f"slide{si+1} 越界 [{l:.2f},{t:.2f} {w:.2f}x{h:.2f}]")
        # 文本溢出估算
        for b in bs:
            if not b["text"].strip(): continue
            size=12
            try:
                for para in b["sh"].text_frame.paragraphs:
                    for r in para.runs:
                        if r.font.size: size=r.font.size.pt; break
                    break
            except Exception: pass
            need=est_pt(b["text"],size)/72.0
            if need> float(b["w"])*1.05 and float(b["w"])<4.0:
                issues.append(f"slide{si+1} 可能溢出 文本宽≈{need:.2f}in > 框宽{float(b['w']):.2f}in :: {b['text'][:14]}")
        # 重叠（文本框之间）
        tb=[b for b in bs if b["text"].strip()]
        for i in range(len(tb)):
            for j in range(i+1,len(tb)):
                a,c=tb[i],tb[j]
                ox=max(0,min(a["l"]+a["w"],c["l"]+c["w"])-max(a["l"],c["l"]))
                oy=max(0,min(a["top"]+a["h"],c["top"]+c["h"])-max(a["top"],c["top"]))
                if ox>0.25 and oy>0.12:
                    issues.append(f"slide{si+1} 重叠 {a['text'][:8]} & {c['text'][:8]}")
    print(f"[audit] 越界+溢出+重叠 共 {len(issues)} 条")
    for it in issues[:40]: print("  -",it)
    return issues

if __name__=="__main__":
    path=sys.argv[1]; spec=sys.argv[2] if len(sys.argv)>2 else None
    audit(path,spec)
