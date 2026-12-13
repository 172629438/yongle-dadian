# -*- coding: utf-8 -*-
p=r'C:\Users\LENOVO\.hanako\skills\pptx-native-pipeline\_demo\build_markets.py'
s=open(p,encoding='utf-8').read()
s=s.replace('华为/沃太/欣旺达(88-96)均','华为/欣旺达(88-96)均')
s=s.replace('阳光(110)最高、仅高于隆基','阳光(125)最高、仅高于隆基')
s=s.replace('国轩/Solis(85-100)压至','国轩(100)/Solis(85)压至')
open(p,'w',encoding='utf-8').write(s); print('ok')
