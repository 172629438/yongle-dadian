# -*- coding: utf-8 -*-
p=r'C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline\_demo\build_markets.py'
s=open(p,encoding='utf-8').read()
n=s.count('"闅嗗熀 261 MONA":(-0.2,0.55)')
s=s.replace('"闅嗗熀 261 MONA":(-0.2,0.55)','"闅嗗熀 261 MONA":(-0.2,-0.5)')
open(p,'w',encoding='utf-8').write(s)
print('replaced',n,'occurrences')
