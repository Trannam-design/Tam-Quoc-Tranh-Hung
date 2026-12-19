import numpy as np, os, json
from PIL import Image
def stripes(path):
    a=np.asarray(Image.open(path).convert('L')).astype(int); out=[]
    for nm,b in [('v',a),('h',a.T)]:
        m=b.mean(0); s=b.std(0); n=len(m)
        for i in range(n):
            nb=[m[j] for j in (i-3,i+3) if 0<=j<n]
            if s[i]<22 and m[i]>190 and min(abs(m[i]-x) for x in nb)>35: out.append(nm+str(i))
            elif s[i]<14 and m[i]<40 and nb and min(abs(m[i]-x) for x in nb)>40 and (i<15 or i>n-16): out.append(nm+'d'+str(i))
    return out
r={}
for f in sorted(os.listdir('ic')):
    k=f[:-5]; o=stripes('ic/'+f); n=stripes('new/'+f) if os.path.exists('new/'+f) else ['none']
    r[k]=(o,n)
bad=[k for k,v in r.items() if v[0]]
print(len(bad), bad)
print('new striped', [ (k,v[1]) for k,v in r.items() if v[1] and v[1]!=['none']])
json.dump(r,open('st2.json','w'))
