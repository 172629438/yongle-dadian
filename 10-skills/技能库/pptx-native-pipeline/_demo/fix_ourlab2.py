# -*- coding: utf-8 -*-
p=r'C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline\_demo\build_markets.py'
s=open(p,encoding='utf-8').read()
s=s.replace('"闅嗗熀 261 MONA":(-0.2,-0.5)','"闅嗗熀 261 MONA":(-0.2,-0.7)')
s=s.replace('("闃冲厜 ST255CS-2H",110,40,"A")','("闃冲厜 ST255CS-2H",125,40,"A")')
open(p,'w',encoding='utf-8').write(s)
print('ok')
