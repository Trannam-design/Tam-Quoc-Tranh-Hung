import numpy as np, os, sys
from PIL import Image
def runs(mask):
    best=cur=0
    for v in mask:
        cur=cur+1 if v else 0; best=max(best,cur)
    return best
def stripes4(path):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int).min(2); out=[]
    for nm,b in [('v',a),('h',a.T)]:
        n=b.shape[1]
        for i in range(n):
            col=b[:,i]
            nbs=[b[:,j] for j in (i-3,i+3) if 0<=j<n]
            diff=np.min([col-x for x in nbs],axis=0)
            m=(col>185)&(diff>30)
            if runs(m)>=35: out.append(nm+str(i))
    return out
if __name__=='__main__':
    d=sys.argv[1]
    r={f[:-5]:stripes4(os.path.join(d,f)) for f in sorted(os.listdir(d))}
    print(len([1 for v in r.values() if v]),{k:v for k,v in r.items() if v})
