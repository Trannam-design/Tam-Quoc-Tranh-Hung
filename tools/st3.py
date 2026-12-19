import numpy as np, os, sys
from PIL import Image
def stripes3(path):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int).min(2); out=[]
    for nm,b in [('v',a),('h',a.T)]:
        n=b.shape[1]; wf=(b>195).mean(0); m=b.mean(0)
        for i in range(n):
            nb=[m[j] for j in (i-3,i+3) if 0<=j<n]
            if wf[i]>.55 and min(m[i]-x for x in nb)>25: out.append(nm+str(i))
    return out
if __name__=='__main__':
    d=sys.argv[1]
    r={f[:-5]:stripes3(os.path.join(d,f)) for f in sorted(os.listdir(d))}
    print(d,{k:v for k,v in r.items() if v})
