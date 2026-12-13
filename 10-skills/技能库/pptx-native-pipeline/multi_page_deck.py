# -*- coding: utf-8 -*-
"""multi_page_deck.py — 复用模板主题/母版/版式/组件，做“页页不同但主题统一”的多页 PPT。
用法: 见 __main__ 示例，或 import 到你的流程。
核心能力:
  new_deck(template)        以模板为底，继承主题/母版/版式
  list_layouts(prs)         列出可用版式名
  add_page(prs,layout,opts) 按版式加一页：标题/子题/要点 + 每页背景变体 + 复用模板图片(logo)
  import_image(src_ppt, slide_i, x,y,w,h)  从模板某页取图片复用
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def C(x):
    x=str(x).lstrip('#'); return RGBColor(int(x[0:2],16),int(x[2:4],16),int(x[4:6],16))

def new_deck(template_path):
    return Presentation(template_path)

def list_layouts(prs):
    out=[]
    for m in prs.slide_masters:
        for ly in m.slide_layouts:
            out.append(ly.name)
    return out

def pick_layout(prs,name_or_idx):
    for m in prs.slide_masters:
        for ly in m.slide_layouts:
            if ly.name==name_or_idx or ly.name==str(name_or_idx):
                return ly
    return prs.slide_layouts[0]

def import_image(src_ppt, slide_i, x, y, w, h):
    """从 src 第 slide_i 页取第一张图片，返回 (img_blob, ext, name) 供 add_picture"""
    p=Presentation(src_ppt); sl=p.slides[slide_i-1]
    for sh in sl.shapes:
        if sh.shape_type==13:
            return sh.image.blob, sh.image.ext, sh.image.filename if hasattr(sh.image,'filename') else None
    return None,None,None

def add_page(prs, layout_name, title="", subtitle="", bullets=None,
             bg_accent=None, bg_band=False,
             reuse_img=None, ix=20, iy=20, iw=1.2, ih=0.6):
    """加一页。bg_accent=每页背景强调色(变体，保持主题统一)；reuse_img=(blob,ext,name) 复用模板图片。"""
    s=prs.slides.add_slide(pick_layout(prs, layout_name))
    if bg_accent:
        # 每页一条强调顶带 + 侧栏，颜色从主题强调色轮换(页页不同)
        band=s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.55))
        band.fill.solid(); band.fill.fore_color.rgb=C(bg_accent); band.line.fill.background(); band.shadow.inherit=False
    if subtitle:
        box=s.shapes.add_textbox(Inches(0.7), Inches(0.75), Inches(12.0), Inches(0.4))
        tf=box.text_frame; tf.word_wrap=True; tf.margin_left=0; tf.margin_top=0
        tf.text=subtitle; tf.paragraphs[0].runs[0].font.size=Pt(11)
    if title:
        box=s.shapes.add_textbox(Inches(0.7), Inches(1.25), Inches(12.0), Inches(0.6))
        tf=box.text_frame; tf.word_wrap=True; tf.margin_left=0; tf.margin_top=0
        tf.text=title; tf.paragraphs[0].runs[0].font.size=Pt(26)
        tf.paragraphs[0].runs[0].font.bold=True
    if bullets:
        box=s.shapes.add_textbox(Inches(0.7), Inches(2.1), Inches(12.0), Inches(4.0))
        tf=box.text_frame; tf.word_wrap=True; tf.margin_left=0; tf.margin_top=0
        for i,it in enumerate(bullets):
            p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
            p.text=it; p.font.size=Pt(16); p.space_after=Pt(10)
    if reuse_img:
        blob,ext,name=reuse_img
        s.shapes.add_picture(__import__("io").BytesIO(blob), Inches(ix), Inches(iy), Inches(iw), Inches(ih))
    return s

if __name__=="__main__":
    import os
    demo=r"C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline\_demo"
    # 以“领导版”为底做三页演示（母版/主题继承），每页背景强调色不同
    base=os.path.join(r"C:\Users\LENOVO\.hanako\session-files","4c5201288c4bd81195ec179c","隆基261系列_价格销量对标_mthxevxy_f07c6434.pptx")
    prs=new_deck(base)
    acc=["C00000","F79646","4BACC6"]
    for i,(t,sub) in enumerate([("国内对标","国标261 vs 同档竞品"),
                                ("海外对标","MONA/满配 vs 阳光/麦田/晶澳"),
                                ("定价策略","低于阳光、高于其他品牌")]):
        add_page(prs,"Title and Content",title=t,subtitle=sub,
                 bullets=[f"要点 {i+1}.1","要点 1.2","要点 1.3"],bg_accent=acc[i%3])
    out=os.path.join(demo,"demo_multipage.pptx"); prs.save(out)
    print("multi-page deck ->",out)
