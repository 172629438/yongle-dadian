# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, r"C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline")
from pptx import Presentation
from pptx.util import Inches
from design_system import DS

prs=Presentation(); prs.slide_width=Inches(13.33); prs.slide_height=Inches(7.5)
s=prs.slides.add_slide(prs.slide_layouts[6]); d=DS(s,"light")
d.bg_light(); d.header_bar("市场策略 —— 9 月市场策略总纲","2026 年 9 月 · 储能产品月度价格会议")
d.card_v(0.7,1.55,3.8,3.3,"欧洲","GP ≥ 45%","守利润 · 做标杆","欧洲工商储主流机型\nST255CS-2H 出货 240-280 台",bar="red")
d.card_v(4.8,1.55,3.8,3.3,"亚非拉","GP 40%","抓重点 · 上量","欧标261 主推\n渠道价 $105 起",bar="gold")
d.card_v(8.9,1.55,3.8,3.3,"中国国内","GP 15%","守底线 · 保份额","国标261 终端 ¥717\n渠道 ¥645",bar="red")
d.chip(0.7,5.1,["欧洲","北美","澳洲","亚非拉","中国国内"],w=1.35,hs=0.5,gap=0.15)
d.arrow(11.2,5.15)
d.takeaway(0.7,5.9,12.0,"渠道选择原则：预留 20% 以上利润区间给渠道，GP 按区域差异化（红=利润标杆，金=重点上量）。")
d.page_no(9)
out=r"C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline\_demo\demo_design_light.pptx"
prs.save(out); print("saved",out)
