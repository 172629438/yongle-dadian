# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, r"C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline")
from pptx import Presentation
from pptx.util import Inches
from design_system import DS

prs=Presentation(); prs.slide_width=Inches(18.9); prs.slide_height=Inches(10.63)
s=prs.slides.add_slide(prs.slide_layouts[6]); d=DS(s)
d.bg(); d.logo()
d.title_block("The Tipping Point",
    "The next challenge is no longer generating more solar energy, it's about how energy is managed. Moving from 'Solar Generator' to 'Solar Power Plant'.",
    top=1.15)
cards=[("01 / Definition","From Solar Generator to Solar Power Plant"),
       ("02 / Market","Building the Next-Gen Solar Power Plant"),
       ("03 / Solution","An Integrated & Smart ESS")]
x=0.95
for lab,sub in cards:
    d.card(x, 3.1, 5.4, 3.7, lab, sub)
    x+=5.75
d.footer(5, ["Part 1","Part 2","Part 3","Part 4","Part 5"], 0, "From Changing Solar...")
out=r"C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline\_demo\demo_design.pptx"
prs.save(out); print("saved",out)
