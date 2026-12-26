import json,sys,os,re,shutil
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../w170')); sys.path.insert(0,os.path.dirname(__file__))
from plan import PLAN,CUT; from gsplit import boxes
from PIL import Image
import numpy as np
R='/mnt/user-data/uploads/07. Tam quốc tranh hùng/game_data/duel/New folder (3)/Nữ/'
OUT=sys.argv[1]; shutil.rmtree(OUT,ignore_errors=True); MAP=[]
def bx(path,key):
    if key in CUT: return CUT[key]
    out=[]; B=[[int(v) for v in b] for b in boxes(path)]; mw=float(np.median([b[2]-b[0] for b in B]))
    for b in B:
        if b[2]-b[0]>1.7*mw:   # two skinny panels merged: split at brightest column near middle
            a=np.asarray(Image.open(path).convert('L').crop(b)).astype(float); w=b[2]-b[0]; c=int(a.mean(0)[w//2-40:w//2+40].argmax())+w//2-40
            out+=[[b[0],b[1],b[0]+c-2,b[3]],[b[0]+c+3,b[1],b[2],b[3]]]
        else: out.append(b)
    return out
for f,d in PLAN.items():
    fs=sorted(x for x in os.listdir(R+f) if x.endswith('.png') and '(1)' not in x)
    os.makedirs(f'{OUT}/{f}',exist_ok=True)
    for k,lab in (('P','Chân dung'),('B','Chiến đấu')):
        n=0
        for x in d[k]:
            m=re.fullmatch(r'(\w{8})(\*)?(?:\[([\d,]+)\])?',x); key,sheet,sel=m.groups()
            src=[q for q in fs if q.startswith(key)][0]; im=Image.open(R+f+'/'+src).convert('RGB')
            parts=bx(R+f+'/'+src,key) if sheet else [None]
            if sel: parts=[parts[int(i)] for i in sel.split(',')]
            for b in parts:
                n+=1; name=f'{f} - {lab}{"" if n==1 else " "+str(n)}'
                (im.crop(tuple(b)) if b else im).save(f'{OUT}/{f}/{name}.jpg',quality=93)
                MAP.append((f,src,list(b) if b else None,name))
    print(f,len(os.listdir(f'{OUT}/{f}')))
json.dump(MAP,open(os.path.join(os.path.dirname(__file__),'map.json'),'w'),ensure_ascii=False,indent=0)
