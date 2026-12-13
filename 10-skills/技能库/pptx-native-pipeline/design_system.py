# -*- coding: utf-8 -*-
"""design_system.py — LONGi 高级版式设计系统（暗夜底 + 卡片/图标框/页脚/统一边距/字重层级）。
这层把"细节"固化：一致的左边距、卡片细边框+圆角+内衬、图标框、页脚面包屑、字重层级、暗色渐变底。
用法: ds = DesignSystem(slide);  ds.bg(); ds.logo(); ds.title_block(...); ds.card(...); ds.footer(...)
"""
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
import copy

def C(x):
    x=str(x).lstrip('#'); return RGBColor(int(x[0:2],16),int(x[2:4],16),int(x[4:6],16))

class DS:
    RED="E60012"; GOLD="D8A948"; BG0="070D1A"; BG1="101F3A"; BLOOM="2B4A73"
    TXT="FFFFFF"; BODY="AEBBD0"; BORDER="2A3D5C"; CARD="14233E"; CARD2="0F1B31"
    DISPLAY="Nunito Sans"; YEN=""; MARGIN=0.95
    def __init__(self, slide, theme="dark"):
        self.s=slide; self.theme=theme
        if theme=="light":
            self.BG="F4F6F9"; self.CARD="FFFFFF"; self.BORDER="DCE3EA"; self.TXT="1F2430"
            self.BODY="6B7280"; self.GOLD="F8B62D"; self.RED="E60012"; self.HLBG="FBE9E9"
        else:
            self.BG0="070D1A"; self.BLOOM="2B4A73"; self.CARD="14233E"; self.CARD2="0F1B31"
            self.BORDER="2A3D5C"; self.TXT="FFFFFF"; self.BODY="AEBBD0"; self.GOLD="D8A948"; self.RED="E60012"
    def _alpha(self, sh, color, a):
        # a: 0-100 透明(100=不透明)
        sh.fill.solid(); srgb=sh.fill._xPr.find(qn('a:solidFill')).find(qn('a:srgbClr'))
        srgb.set('val', str(color));
        for t in list(srgb): srgb.remove(t)
        el=srgb.makeelement(qn('a:alpha'), {'val':str(int(a*1000))}); srgb.append(el)
    def bg(self):
        r=self.s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0),Inches(0),Inches(18.9),Inches(10.63))
        r.fill.solid(); r.fill.fore_color.rgb=C(self.BG0); r.line.fill.background(); r.shadow.inherit=False
        r.fill.fore_color.rgb=C(self.BG0)
        # 左上光晕
        o=self.s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(-4),Inches(-4),Inches(12),Inches(8))
        o.fill.solid(); o.fill.fore_color.rgb=C(self.BLOOM); o.line.fill.background(); o.shadow.inherit=False
        self._alpha(o,self.BLOOM,18)
        # 右下微光
        o2=self.s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(12),Inches(7),Inches(9),Inches(6))
        o2.fill.solid(); o2.fill.fore_color.rgb=C("1E3C63"); o2.line.fill.background(); o2.shadow.inherit=False
        self._alpha(o2,"1E3C63",12)
    def logo(self, x=None, y=None):
        x=x if x is not None else self.MARGIN; y=y if y is not None else 0.5
        b=self.s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x),Inches(y),Inches(0.28),Inches(0.34))
        b.fill.solid(); b.fill.fore_color.rgb=C(self.RED); b.line.fill.background(); b.shadow.inherit=False
        t=self.s.shapes.add_textbox(Inches(x+0.38),Inches(y-0.02),Inches(3.0),Inches(0.4))
        tf=t.text_frame; tf.word_wrap=False; tf.margin_left=0; tf.margin_top=0
        p=tf.paragraphs[0]; run=p.add_run(); run.text="LONGi Energy Storage"
        run.font.size=Pt(13); run.font.bold=True; run.font.color.rgb=C(self.TXT); run.font.name=self.DISPLAY
    def title_block(self, title, lead=None, top=1.15):
        m=self.MARGIN
        t=self.s.shapes.add_textbox(Inches(m),Inches(top),Inches(14.0),Inches(1.0))
        tf=t.text_frame; tf.word_wrap=True; tf.margin_left=0; tf.margin_top=0
        p=tf.paragraphs[0]; r=p.add_run(); r.text=title; r.font.size=Pt(40); r.font.bold=True
        r.font.color.rgb=C(self.TXT); r.font.name=self.DISPLAY
        if lead:
            t2=self.s.shapes.add_textbox(Inches(m),Inches(top+1.05),Inches(14.2),Inches(1.1))
            tf2=t2.text_frame; tf2.word_wrap=True; tf2.margin_left=0; tf2.margin_top=0
            p2=tf2.paragraphs[0]; r2=p2.add_run(); r2.text=lead; r2.font.size=Pt(16); r2.font.color.rgb=C(self.BODY)
            r2.font.name=self.DISPLAY
    def card(self, x, y, w, h, label, sub, icon=None, accent=None):
        accent=accent or self.GOLD
        p=self.s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(h))
        p.fill.solid(); p.fill.fore_color.rgb=C(self.CARD); p.line.color.rgb=C(self.BORDER); p.line.width=Pt(1)
        p.shadow.inherit=False
        try: p.adjustments[0]=0.04
        except Exception: pass
        # 图标框
        iw=0.62
        if icon:
            ic=self.s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x+w/2-iw/2),Inches(y+0.32),Inches(iw),Inches(iw))
            ic.fill.solid(); ic.fill.fore_color.rgb=C(self.CARD2); ic.line.color.rgb=C(accent); ic.line.width=Pt(1)
            ic.shadow.inherit=False
            try: ic.adjustments[0]=0.25
            except Exception: pass
        lt=self.s.shapes.add_textbox(Inches(x+0.3),Inches(y+1.05),Inches(w-0.6),Inches(0.5))
        tf=lt.text_frame; tf.word_wrap=True; tf.margin_left=0; tf.margin_top=0
        pr=tf.paragraphs[0]; pr.alignment=PP_ALIGN.CENTER
        rr=pr.add_run(); rr.text=label; rr.font.size=Pt(20); rr.font.bold=True; rr.font.color.rgb=C(self.TXT); rr.font.name=self.DISPLAY
        if sub:
            st=self.s.shapes.add_textbox(Inches(x+0.3),Inches(y+1.62),Inches(w-0.6),Inches(0.6))
            tf2=st.text_frame; tf2.word_wrap=True; tf2.margin_left=0; tf2.margin_top=0
            pr2=tf2.paragraphs[0]; pr2.alignment=PP_ALIGN.CENTER
            r2=pr2.add_run(); r2.text=sub; r2.font.size=Pt(13); r2.font.color.rgb=C(self.BODY); r2.font.name=self.DISPLAY
        return p
    def footer(self, page, sections, cur, section_label):
        m=self.MARGIN; y=9.55
        crumb="  |  ".join([(f"（{s}）" if i==cur else s) for i,s in enumerate(sections)])
        t=self.s.shapes.add_textbox(Inches(m),Inches(y),Inches(14.5),Inches(0.4))
        tf=t.text_frame; tf.word_wrap=True; tf.margin_left=0; tf.margin_top=0
        pr=tf.paragraphs[0]; r=pr.add_run(); r.text=crumb; r.font.size=Pt(12); r.font.color.rgb=C(self.BODY)
        r.font.name=self.DISPLAY
        # 金色章节行
        g=self.s.shapes.add_textbox(Inches(m),Inches(y+0.3),Inches(14.5),Inches(0.4))
        tf2=g.text_frame; tf2.word_wrap=True; tf2.margin_left=0; tf2.margin_top=0
        pr2=tf2.paragraphs[0]; r2=pr2.add_run(); r2.text=section_label; r2.font.size=Pt(13); r2.font.bold=True
        r2.font.color.rgb=C(self.GOLD); r2.font.name=self.DISPLAY
        # 页码
        pn=self.s.shapes.add_textbox(Inches(17.4),Inches(y+0.3),Inches(0.9),Inches(0.4))
        tf3=pn.text_frame; tf3.margin_left=0; tf3.margin_top=0
        pr3=tf3.paragraphs[0]; pr3.alignment=PP_ALIGN.RIGHT
        r3=pr3.add_run(); r3.text=str(page); r3.font.size=Pt(12); r3.font.color.rgb=C(self.BODY); r3.font.name=self.DISPLAY

    # ============ 浅色主题组件 ============
    def bg_light(self):
        r=self.s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0),Inches(0),Inches(13.33),Inches(7.5))
        r.fill.solid(); r.fill.fore_color.rgb=C(self.BG if hasattr(self,'BG') else self.BG0); r.line.fill.background(); r.shadow.inherit=False
    def header_bar(self, title, sub=None):
        m=self.MARGIN if hasattr(self,'MARGIN') else 0.7
        bar=self.s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(m),Inches(0.45),Inches(0.11),Inches(0.55))
        bar.fill.solid(); bar.fill.fore_color.rgb=C(self.RED); bar.line.fill.background(); bar.shadow.inherit=False
        t=self.s.shapes.add_textbox(Inches(m+0.25),Inches(0.4),Inches(10.5),Inches(0.6))
        tf=t.text_frame; tf.word_wrap=True; tf.margin_left=0; tf.margin_top=0
        p=tf.paragraphs[0]; r=p.add_run(); r.text=title; r.font.size=Pt(22); r.font.bold=True; r.font.color.rgb=C(self.TXT); r.font.name=self.DISPLAY
        # 右上 logo + 机密标
        lg=self.s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(11.9),Inches(0.5),Inches(0.22),Inches(0.26))
        lg.fill.solid(); lg.fill.fore_color.rgb=C(self.RED); lg.line.fill.background(); lg.shadow.inherit=False
        nm=self.s.shapes.add_textbox(Inches(12.16),Inches(0.48),Inches(1.0),Inches(0.3))
        tf2=nm.text_frame; tf2.margin_left=0; tf2.margin_top=0
        p2=tf2.paragraphs[0]; r2=p2.add_run(); r2.text="LONGi"; r2.font.size=Pt(12); r2.font.bold=True; r2.font.color.rgb=C(self.TXT); r2.font.name=self.DISPLAY
        tg=self.s.shapes.add_textbox(Inches(10.1),Inches(0.6),Inches(0.9),Inches(0.3))
        tf3=tg.text_frame; tf3.margin_left=0; tf3.margin_top=0
        p3=tf3.paragraphs[0]; p3.alignment=PP_ALIGN.RIGHT; r3=p3.add_run(); r3.text="商密 AA"; r3.font.size=Pt(10); r3.font.bold=True; r3.font.color.rgb=C(self.RED); r3.font.name=self.DISPLAY
        if sub:
            st=self.s.shapes.add_textbox(Inches(m),Inches(1.05),Inches(10.5),Inches(0.3))
            tf4=st.text_frame; tf4.margin_left=0; tf4.margin_top=0
            p4=tf4.paragraphs[0]; r4=p4.add_run(); r4.text=sub; r4.font.size=Pt(11); r4.font.color.rgb=C(self.BODY); r4.font.name=self.DISPLAY
    def card_v(self, x, y, w, h, title, value, sub, body, bar="red"):
        p=self.s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(h))
        p.fill.solid(); p.fill.fore_color.rgb=C(self.CARD); p.line.color.rgb=C(self.BORDER); p.line.width=Pt(1); p.shadow.inherit=False
        try: p.adjustments[0]=0.05
        except Exception: pass
        b=self.s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x),Inches(y+0.12),Inches(0.08),Inches(h-0.24))
        b.fill.solid(); b.fill.fore_color.rgb=C(self.RED if bar=="red" else self.GOLD); b.line.fill.background(); b.shadow.inherit=False
        m=x+0.3
        tt=self.s.shapes.add_textbox(Inches(m),Inches(y+0.15),Inches(w-0.5),Inches(0.4))
        tf=tt.text_frame; tf.word_wrap=True; tf.margin_left=0; tf.margin_top=0
        p1=tf.paragraphs[0]; r=p1.add_run(); r.text=title; r.font.size=Pt(17); r.font.bold=True; r.font.color.rgb=C(self.TXT); r.font.name=self.DISPLAY
        vv=self.s.shapes.add_textbox(Inches(m),Inches(y+0.6),Inches(w-0.5),Inches(0.6))
        tf2=vv.text_frame; tf2.margin_left=0; tf2.margin_top=0
        p2=tf2.paragraphs[0]; r2=p2.add_run(); r2.text=value; r2.font.size=Pt(26); r2.font.bold=True; r2.font.color.rgb=C(self.RED if bar=="red" else self.GOLD); r2.font.name=self.DISPLAY
        ss=self.s.shapes.add_textbox(Inches(m),Inches(y+1.3),Inches(w-0.5),Inches(0.4))
        tf3=ss.text_frame; tf3.word_wrap=True; tf3.margin_left=0; tf3.margin_top=0
        p3=tf3.paragraphs[0]; r3=p3.add_run(); r3.text=sub; r3.font.size=Pt(13); r3.font.bold=True; r3.font.color.rgb=C(self.TXT); r3.font.name=self.DISPLAY
        if body:
            bb=self.s.shapes.add_textbox(Inches(m),Inches(y+1.75),Inches(w-0.5),Inches(h-1.9))
            tf4=bb.text_frame; tf4.word_wrap=True; tf4.margin_left=0; tf4.margin_top=0
            p4=tf4.paragraphs[0]; r4=p4.add_run(); r4.text=body; r4.font.size=Pt(11); r4.font.color.rgb=C(self.BODY); r4.font.name=self.DISPLAY
    def takeaway(self, x, y, w, text):
        p=self.s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(0.75))
        p.fill.solid(); p.fill.fore_color.rgb=C(self.HLBG); p.line.fill.background(); p.shadow.inherit=False
        try: p.adjustments[0]=0.4
        except Exception: pass
        t=self.s.shapes.add_textbox(Inches(x+0.3),Inches(y+0.12),Inches(w-0.6),Inches(0.5))
        tf=t.text_frame; tf.word_wrap=True; tf.margin_left=0; tf.margin_top=0
        p1=tf.paragraphs[0]; r=p1.add_run(); r.text=text; r.font.size=Pt(14); r.font.bold=True; r.font.color.rgb=C(self.RED); r.font.name=self.DISPLAY
    def chip(self, x, y, labels, w=1.4, hs=0.5, gap=0.12):
        for i,lb in enumerate(labels):
            px=x+i*(w+gap)
            c=self.s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(px),Inches(y),Inches(w),Inches(hs))
            c.fill.solid(); c.fill.fore_color.rgb=C(self.CARD); c.line.color.rgb=C(self.BORDER); c.line.width=Pt(1); c.shadow.inherit=False
            try: c.adjustments[0]=0.5
            except Exception: pass
            t=self.s.shapes.add_textbox(Inches(px),Inches(y+0.08),Inches(w),Inches(0.36))
            tf=t.text_frame; tf.margin_left=0; tf.margin_top=0
            p1=tf.paragraphs[0]; p1.alignment=PP_ALIGN.CENTER; r=p1.add_run(); r.text=lb; r.font.size=Pt(12); r.font.bold=True; r.font.color.rgb=C(self.TXT); r.font.name=self.DISPLAY
    def arrow(self, x, y):
        a=self.s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x),Inches(y),Inches(0.5),Inches(0.3))
        a.fill.solid(); a.fill.fore_color.rgb=C(self.RED); a.line.fill.background(); a.shadow.inherit=False
    def page_no(self, n, x=12.6, y=7.0):
        t=self.s.shapes.add_textbox(Inches(x),Inches(y),Inches(0.5),Inches(0.3))
        tf=t.text_frame; tf.margin_left=0; tf.margin_top=0
        p1=tf.paragraphs[0]; p1.alignment=PP_ALIGN.RIGHT; r=p1.add_run(); r.text=str(n); r.font.size=Pt(11); r.font.color.rgb=C(self.BODY); r.font.name=self.DISPLAY
