# -*- coding: utf-8 -*-
"""build_markets.py — 把海外页拆成 欧洲/澳洲/巴基斯坦 三张市场图（红主题，MONA+满配，成本线85/125，阳光唯一高于隆基）。"""
import sys; sys.path.insert(0, r"C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline\_demo")
import opt_layout as O
from pptx import Presentation

SRC=r"C:\Users\LENOVO\.hanako\session-files\4c5201288c4bd81195ec179c\隆基261系列_价格销量对标_矫正版_mti2ce5t_11704f36.pptx"
OUT=r"./隆基261系列_价格销量对标_三市场版.pptx"

def cfg_market(title, sub, pmax, smax, pticks, sticks, comps, ourlab, left, legour, legend, logic, mona_sales=80, pro_sales=20, clab=None):
    points=[]
    points.append(("隆基 261 MONA",108,mona_sales,True,"A"))
    points.append(("隆基 PRO 满配 AC+DC",145,pro_sales,True,"C"))
    for name,price,sales,scen in comps:
        points.append((name,price,sales,False,scen))
    return {"title":title,"sub":sub,"pmin":72,"pmax":pmax,"smin":0,"smax":smax,"pticks":pticks,"sticks":sticks,"clab":clab or {},
            "xaxis":"月 销（台/月）→","yaxis":"价格↑",
            "cost":{"A":85,"C":125},"clabel":{"A":"MONA成本线 €85","C":"满配成本线 €125"},
            "points":points,"ourlab":ourlab,
            "gpmap":{"隆基 261 MONA":22,"隆基 PRO 满配 AC+DC":15},
            "left":left,"pv":lambda p:f"€{p}/kWh",
            "legour":legour,"legend":legend,"logic":logic}

EU=cfg_market("竞对信息 · 261系列对标定位（欧洲 · €/kWh）",
    "横轴 = 月销量（台/月）  纵轴 = 价格（€/kWh） · MONA 108 / 满配 145，GP 22%/15%",
    155,280,[90,100,110,120,130,140,150],[50,100,150,200,250],
    [("阳光 ST255CS-2H",132,260,"A"),("华为 LUNA2000-215-2S10",96,120,"A"),
     ("欣旺达 OASIS L261",88,70,"A")],
    {"隆基 261 MONA":(0.34,-0.14),"隆基 PRO 满配 AC+DC":(0.34,-0.14)},"阳光 ST255CS-2H",
    ("隆基 261 系列","MONA / 满配"),[("A","竞品","阳光 / 华为 / 欣旺达")],
    "欧洲：阳光(132)最高、高于隆基；华为/欣旺达(88-96)均低于隆基(MONA 108)。",
    clab={"华为 LUNA2000-215-2S10":(0.22,-0.34),"欣旺达 OASIS L261":(0.22,0.34)})

AU=cfg_market("竞对信息 · 261系列对标定位（澳洲 · €/kWh）",
    "横轴 = 月销量（台/月）  纵轴 = 价格（€/kWh） · MONA 108 / 满配 145，GP 22%/15%",
    155,115,[90,100,110,120,130,140,150],[20,40,60,80,100],
    [("阳光 ST255CS-2H",130,90,"A"),("晶科 SUNGIGA JKS-261",97,40,"A"),
     ("固德威 GW125/261",90,25,"A")],
    {"隆基 261 MONA":(0.34,-0.14),"隆基 PRO 满配 AC+DC":(0.34,-0.14)},"阳光 ST255CS-2H",
    ("隆基 261 系列","MONA / 满配"),[("A","竞品","阳光 / 晶科 / 固德威")],
    "澳洲：阳光(130)最高；晶科/固德威(90-97)均低于隆基(MONA 108)。",
    clab={"晶科 SUNGIGA JKS-261":(0.22,-0.34),"固德威 GW125/261":(0.22,0.34)})

PK=cfg_market("竞对信息 · 261系列对标定位（巴基斯坦 · €/kWh）",
    "横轴 = 月销量（台/月）  纵轴 = 价格（€/kWh） · MONA 108 / 满配 145，GP 22%/15%",
    155,60,[90,100,110,120,130,140,150],[10,20,30,40,50],
    [("阳光 ST255CS-2H",125,40,"A"),("国轩 eBlock-261",100,15,"A"),
     ("Solis (Solis S6)",85,8,"A")],
    {"隆基 261 MONA":(0.34,-0.14),"隆基 PRO 满配 AC+DC":(0.34,-0.14)},"阳光 ST255CS-2H",
    ("隆基 261 系列","MONA / 满配"),[("A","竞品","阳光 / 国轩 / Solis")],
    "巴基斯坦：阳光(125)最高、仅高于隆基；国轩(100)/Solis(85)压至低于隆基(MONA 108)。",
    mona_sales=25, pro_sales=10,
    clab={"国轩 eBlock-261":(0.22,-0.34),"Solis (Solis S6)":(0.22,0.34)})

def main():
    prs=Presentation(SRC)
    # 保留 slide1(国内)，把 slide2 改成 欧洲
    O.clear(prs.slides[1])
    O.chart(prs.slides[1], EU, EU["title"], EU["sub"], 2)
    # 追加 澳洲、巴基斯坦
    for cfg,idx in [(AU,3),(PK,4)]:
        sl=prs.slides.add_slide(prs.slide_layouts[6])
        O.chart(sl, cfg, cfg["title"], cfg["sub"], idx)
    prs.save(OUT); print("saved",OUT)

if __name__=="__main__": main()
