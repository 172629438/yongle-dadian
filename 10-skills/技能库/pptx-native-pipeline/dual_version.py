# -*- coding: utf-8 -*-
"""dual_version.py — 由业务数据自动生成 海外€/kWh + 国内￥/kWh 两套 config。
用法: python dual_version.py 数据.json [outdir]  (数据见下方示例)
axis 范围自动含成本线，销量轴自动含全部销量。
"""
import sys, json, os

def nice_ticks(lo,hi,n=7):
    span=hi-lo; step=max(1,round(span/(n-1)))
    step=round(step)
    lo2=lo-(lo%step); hi2=hi+(step-(hi%step))
    return lo2,hi2,[lo2+i*step for i in range(int((hi2-lo2)/step)+1)]

def build_cfg(dat,cur,unit):
    prices=[x["price"] for x in dat["products"]]+list(dat.get("cost",{}).values())
    sales=[x["sales"] for x in dat["products"]]
    pmin,pmax,pticks=nice_ticks(min(prices),max(prices))
    smin,smax,sticks=nice_ticks(0,max(sales))
    sym=unit
    symp="€" if cur=="€" else "￥"
    pv=f"{symp}{{}}/kWh"
    cfmt=f"{symp}{{}}/kWh"
    return {
        "title":dat["title"].format(unit=sym),
        "sub":dat.get("sub",""),
        "axes":{
            "x":{"label":"月 销（台/月）→","ticks":sticks,"min":smin,"max":smax},
            "y":{"label":f"价 格（{sym}）↑","ticks":pticks,"min":pmin,"max":pmax},
        },
        "costmap":dat["cost"], "clabel":dat["clabel"],
        "cfmt":cfmt, "pv":pv,
        "gpmap":{x["name"]:x["gp"] for x in dat["products"] if x.get("ours")},
        "ourlab":dat.get("ourlab",{}),
        "products":[[x["name"],x["price"],x["sales"],x.get("ours",False),x["scen"]] for x in dat["products"]],
        "leg_our":dat["leg_our"], "legend":dat["legend"], "logic":dat.get("logic",""),
    }

def main(datajson,outdir="."):
    dat=json.load(open(datajson,encoding="utf-8"))
    for tag,cur,unit in [("_eu","€","€/kWh"),("_cn","￥","￥/kWh")]:
        cfg=build_cfg(dat,cur,unit)
        cfg["title"]=dat["title"].format(unit=unit)
        p=os.path.join(outdir, os.path.splitext(os.path.basename(datajson))[0]+tag+".json")
        json.dump(cfg,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
        print("wrote",p)

if __name__=="__main__":
    main(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else ".")
