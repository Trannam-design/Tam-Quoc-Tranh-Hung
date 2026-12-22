import numpy as np
from PIL import Image
def seams(a, k):
    g=(np.abs(np.diff(a,axis=1))>20).mean(axis=0); n=len(g)
    idx=[i for i in np.argsort(-g)[:60] if g[i]>.3 and 40<i<n-40]
    cl=[]
    for i in sorted(idx):
        if cl and i-cl[-1][-1]<=25: cl[-1].append(int(i))
        else: cl.append([int(i)])
    cl.sort(key=lambda c:-max(g[c])); cl=sorted(cl[:k])
    if len(cl)<k: raise SystemExit('seams')
    return [(c[0]+1 if len(c)==1 else c[0], c[-1]+1) for c in cl]
def cuts(n, ss):
    out=[];p=0
    for a,b in ss: out.append((p,a)); p=b
    out.append((p,n)); return out
def split(path):
    im=Image.open(path).convert('RGB'); a=np.asarray(im.convert('L'),dtype=float); H,W=a.shape
    if W>H*1.3:
        cs=cuts(W,seams(a,2)); ps=[im.crop((x0,0,x1,H)) for x0,x1 in cs]
        return {'i':ps[0],'p':ps[1],'b':ps[2]}
    (l0,l1),(r0,r1)=cuts(W,seams(a,1))
    left=a[:,l0:l1].T
    (t0,t1),(b0,b1)=cuts(H,seams(left,1))
    return {'i':im.crop((l0,t0,l1,t1)),'p':im.crop((l0,b0,l1,b1)),'b':im.crop((r0,0,r1,H))}
