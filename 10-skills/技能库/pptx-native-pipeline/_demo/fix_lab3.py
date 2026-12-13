# -*- coding: utf-8 -*-
p=r'C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline\_demo\build_markets.py'
s=open(p,encoding='utf-8').read()
s=s.replace('"pmin":55,','"pmin":72,')
s=s.replace('"闅嗗熀 261 MONA":(-0.2,-0.7)','"闅嗗熀 261 MONA":(0.34,-0.14)')
s=s.replace('"闅嗗熀 PRO 婊￠厤 AC+DC":(0.5,-0.12)','"闅嗗熀 PRO 婊￠厤 AC+DC":(0.34,-0.14)')
open(p,'w',encoding='utf-8').write(s); print('ok')
