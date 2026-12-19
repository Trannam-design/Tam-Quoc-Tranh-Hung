import json, sys
sys.path.insert(0,'/tmp/a7')
from PIL import Image
from st3 import stripes3
from st4 import stripes4
s=json.load(open('st2.json')); res={}
import os
for f in sorted(os.listdir('ic')):
    k=f[:-5]; p='ic/'+f
    L=set(s[k][0])|set(stripes3(p))|set(stripes4(p))
    if not L: continue
    l,t,r,b=0,0,112,112
    for st in L:
        hv=st[0]; i=int(''.join(c for c in st[1:] if c.isdigit()))
        if hv=='v':
            if i<40: l=max(l,i+2)
            elif i>72: r=min(r,i-1)
        else:
            if i<40: t=max(t,i+2)
            elif i>72: b=min(b,i-1)
    w,h=r-l,b-t; S=min(w,h); x=l+(w-S)//2
    Image.open(p).convert('RGB').crop((x,t,x+S,t+S)).resize((112,112),Image.LANCZOS).save(f'fix/{k}.webp',quality=85)
    res[k]=sorted(L)
json.dump(res,open('fixlist.json','w')); print(len(res))
