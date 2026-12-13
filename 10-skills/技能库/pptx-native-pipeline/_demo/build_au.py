# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, r"C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline\_demo")
from build_matrix2 import build
from pptx import Presentation
from pptx.util import Inches

AU={
 "title":"澳洲 · 261 系列竞品参数对比（关键参数）",
 "sub":"隆基 vs 阳光(标杆) vs 晶科/固德威(知名) —— ▲绿=竞品领先(对手强)　▼橙=竞品落后(对手弱)　＝同档/未标",
 "products":[{"name":"隆基 261 MONA","tag":"隆基"},{"name":"阳光 ST255CS-2H","tag":"标杆"},
             {"name":"晶科 SUNGIGA JKS-261","tag":"知名"},{"name":"固德威 GW125/261","tag":"知名"}],
 "groups":[
   ("电性能",[
     {"name":"额定容量 kWh","vals":["261","257","261","261"],"marks":["ref","down","tie","tie"]},
     {"name":"PCS 功率 kW","vals":["125/250","110","135/125","125"],"marks":["ref","down","down","down"]},
     {"name":"系统效率 RTE","vals":["≥90.3%",">90%","—","—"],"marks":["ref","tie","tie","tie"]}]),
   ("寿命",[
     {"name":"循环寿命","vals":["8000","8000","—","—"],"marks":["ref","tie","tie","tie"]}]),
   ("安全防护",[
     {"name":"防护等级","vals":["IP55","IP55","IP55","IP54"],"marks":["ref","tie","tie","down"]},
     {"name":"防腐等级","vals":["C4(选C5)","C4(选C5)","C3(选C5)","C4(选C5)"],"marks":["ref","tie","down","tie"]}]),
   ("并网能力",[
     {"name":"构网/离网","vals":["支持(选配)","构网","—","—"],"marks":["ref","up","tie","tie"]}]),
   ("外型/运行",[
     {"name":"尺寸 宽深高mm","vals":["1900×1600×2350","1150×2450×1610","1000×2400×1400","1050×2250×1400"],"marks":["ref","up","up","up"]},
     {"name":"重量 kg","vals":["4511","≤3200","—","2580"],"marks":["ref","up","tie","up"]},
     {"name":"噪音 dB","vals":["66.9","≤65","—","≤70"],"marks":["ref","up","tie","down"]}]),
 ],
 "takeaway":"隆基与阳光同档，仅构网、体积重量略逊；电性能领先或持平晶科/固德威。",
 "gap":"差距：更大更重、构网型不如阳光成熟。优势：PCS 125/250kW、261kWh；晶科/固德威 RTE/循环/构网 资料未标。",
}
def main():
    prs=Presentation(); prs.slide_width=Inches(13.33); prs.slide_height=Inches(7.5)
    build(prs,AU,1)
    prs.save(r"./隆基261系列_竞品矩阵_澳洲.pptx"); print("saved")
if __name__=="__main__": main()
