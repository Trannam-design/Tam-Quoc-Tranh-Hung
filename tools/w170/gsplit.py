import numpy as np
from PIL import Image
def runs(mask, n, minw=2):
    out=[];i=0
    while i<n:
        if mask[i]:
            j=i
            while j<n and mask[j]: j+=1
            if j-i>=minw: out.append((i,j))
            i=j
        else: i+=1
    return out
def gut(a, axis):
    # a: HxWx3 uint8; returns boolean per column (axis=1) or row (axis=0)
    g=a.mean(axis=2)
    m=g.mean(axis=0 if axis==1 else 1); s=g.std(axis=0 if axis==1 else 1)
    return (m>215)&(s<25), (m>225)&(s<16)
def split(a, depth=0, out=None, off=(0,0)):
    if out is None: out=[]
    H,W=a.shape[:2]
    for axis in (1,0):
        n=W if axis==1 else H
        lo,st=gut(a,axis)
        r=[x for x in runs(lo,n,1) if x[0]>n*0.08 and x[1]<n*0.92 and st[x[0]:x[1]].any()]
        # drop runs that would leave a piece narrower than 200 px
        ok=[];prev=0
        for x in r:
            if x[0]-prev>=200: ok.append(x); prev=x[1]
        if ok and n-ok[-1][1]<200: ok.pop()
        r=ok
        if r and depth<6:
            cuts=[0]; 
            for s,e in r: cuts+=[s,e]
            cuts.append(n)
            for k in range(0,len(cuts),2):
                s,e=cuts[k],cuts[k+1]
                if e-s<60: continue
                sub=a[:,s:e] if axis==1 else a[s:e]
                split(sub,depth+1,out,(off[0]+(s if axis==1 else 0),off[1]+(s if axis==0 else 0)))
            return out
    # trim white borders
    g=a.mean(axis=2); cm=(g.mean(0)>215)&(g.std(0)<25); rm=(g.mean(1)>215)&(g.std(1)<25)
    cm[3:-3]=False if False else cm[3:-3]
    xs=np.where(~cm)[0]; ys=np.where(~rm)[0]
    if len(xs)<60 or len(ys)<60: return out
    x0,x1,y0,y1=xs[0],xs[-1]+1,ys[0],ys[-1]+1
    sub=a[y0:y1,x0:x1]
    if sub.mean(axis=2).std()<20: return out
    out.append((off[0]+x0,off[1]+y0,off[0]+x1,off[1]+y1))
    return out
def boxes(path):
    a=np.asarray(Image.open(path).convert('RGB'))
    return split(a)
if __name__=='__main__':
    import sys
    for p in sys.argv[1:]: print(p.split('/')[-1], boxes(p))
