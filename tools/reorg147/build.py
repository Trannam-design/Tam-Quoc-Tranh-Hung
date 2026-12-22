import sys, os, json, re, hashlib, shutil
sys.path.insert(0,'/tmp/w8'); sys.path.insert(0,'/tmp/w8/tools')
import numpy as np
from PIL import Image
from map import M, NEWDEF, UNKNOWN
from split import split
DU='/mnt/user-data/uploads/07. Tam quốc tranh hùng/game_data/duel/'
F3=DU+'New folder (3)/'; F2=DU+'New folder (2)/'; REV='/tmp/rev/TamQuoc_NuTuong_ChienDau_REVISED/assets/'
REPO='/home/user/repo/'; OUT='/tmp/w8/out/'
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
s=open(REPO+'index.html',encoding='utf8').read(); i=s.index('window.__TQ_DATA__=')+19
D,_=json.JSONDecoder().raw_decode(s[i:]); NAME={o['id']:o['n'] for o in D['officers']['officers']}
def th(im):
    im=im.convert('L'); W,H=im.size
    if W/H>2/3: w=H*2/3; im=im.crop((int((W-w)/2),0,int((W+w)/2),H))
    else: im=im.crop((0,0,W,int(W*1.5)))
    return np.asarray(im.resize((32,48)),dtype=float)
def thi(im):
    im=im.convert('L'); W,H=im.size; S=min(W,H); return np.asarray(im.crop(((W-S)//2,0,(W-S)//2+S,S)).resize((40,40)),dtype=float)
ops=[]; used=set(); report={}
md5=lambda p: hashlib.md5(open(p,'rb').read()).hexdigest()
for oid,lst in M.items():
    nm=NAME[oid]; dst=OUT+nm+'/'; os.makedirs(dst+'_Gốc',exist_ok=True)
    items=[]; nsheet=0
    for e in lst:
        if e[0]=='sh':
            nsheet+=1; used.add(e[1])
            ops.append({'op':'move','src':'New folder (3)/'+e[1],'dst':f'{nm}/_Gốc/{nm} - Ảnh ghép {nsheet}.png'})
            shutil.copy(F3+e[1],dst+f'_Gốc/{nm} - Ảnh ghép {nsheet}.png')
            for k,im in split(F3+e[1]).items(): items.append({'t':'new','k':k,'im':im,'ext':'.png','from':e[1]+'#'+k})
        else:
            p={'f3':F3,'f2':F2,'rev':REV}[e[0]]+e[1]
            if not os.path.exists(p): raise SystemExit('missing '+p)
            if e[0]=='f3': used.add(e[1])
            items.append({'t':{'f3':'move','f2':'copy','rev':'new'}[e[0]],'src':e[1],'path':p,'k':e[2],'im':Image.open(p).convert('RGB'),'ext':os.path.splitext(p)[1].lower(),'from':e[0]+':'+e[1]})
    # default = in-game picture for women whose default is unchanged
    if oid not in NEWDEF:
        for k in 'pb':
            g=REPO+f'art/{k}/{oid}.webp'
            if not os.path.exists(g): continue
            G=th(Image.open(g)); c=[(abs(th(x['im'])-G).mean(),n) for n,x in enumerate(items) if x['k']==k]
            if c:
                dmin,n=min(c)
                if dmin<12: x=items.pop(n); items.insert(min(j for j,y in enumerate(items+[x]) if y['k']==k) if any(y['k']==k for y in items) else len(items), x)
                else: report.setdefault(oid,[]).append(f'{k}: in-game picture not found among sources (best {dmin:.0f})')
    # icons: first kept, others spare; p/b: drop near-duplicates
    keep={'i':[], 'p':[], 'b':[]}; spare=[]
    for x in items:
        k=x['k']; T=(thi if k=='i' else th)(x['im'])
        if k=='i':
            if keep['i']: spare.append((x,'Icon dư'))
            else: keep['i'].append(x)
            continue
        if any(abs(T-y['T']).mean()<6 for y in keep[k]): spare.append((x,'trùng')); continue
        x['T']=T; keep[k].append(x)
    lab={'i':'Icon','p':'Chân dung','b':'Chiến đấu'}
    def put(x,rel):
        if x['t']=='new': x['im'].save(OUT+rel) if x['ext']=='.png' else x['im'].save(OUT+rel,quality=95); ops.append({'op':'new','dst':rel})
        else: shutil.copy(x['path'],OUT+rel); ops.append({'op':x['t'],'src':('New folder (3)/' if x['t']=='move' else 'New folder (2)/')+x['src'],'dst':rel})
    for k in 'ipb':
        for n,x in enumerate(keep[k]):
            rel=f"{nm}/{nm} - {lab[k]}{'' if n==0 else ' '+str(n+1)}{x['ext']}"; put(x,rel); x['rel']=rel
    for n,(x,why) in enumerate(spare):
        if x['t']=='new': continue   # a cut panel equal to a file already kept: not written
        rel=f"{nm}/_Gốc/{nm} - {why} {n+1}{x['ext']}"; put(x,rel)
    if not os.listdir(dst+'_Gốc'): os.rmdir(dst+'_Gốc')
    report.setdefault(oid,[]).insert(0, f"{nm}: icon {len(keep['i'])}, chân dung {len(keep['p'])}, chiến đấu {len(keep['b'])}, dư {len(spare)}")
    json.dump({k:[y.get('rel') for y in v] for k,v in keep.items()}, open(dst+'.keep.json','w'), ensure_ascii=False)
for u in UNKNOWN:
    used.add(u); rel='Chưa rõ tên/'+os.path.basename(u); os.makedirs(OUT+'Chưa rõ tên',exist_ok=True); shutil.copy(F3+u,OUT+rel); ops.append({'op':'move','src':'New folder (3)/'+u,'dst':rel})
# files in folder 3 not used: exact duplicates of used files -> _Trùng lặp, others reported
hs={md5(F3+u):u for u in used}
left=[]
for r,ds,fs in os.walk(F3):
    for f in fs:
        rel=os.path.relpath(os.path.join(r,f),F3)
        if rel.endswith('.zip') or rel in used: continue
        h=md5(F3+rel)
        if h in hs: ops.append({'op':'move','src':'New folder (3)/'+rel,'dst':'_Trùng lặp/'+rel.replace('/',' - ')})
        else: left.append(rel)
json.dump(ops,open('/tmp/w8/ops.json','w'),ensure_ascii=False,indent=0)
for k,v in report.items(): print(k,' | '.join(v))
print('LEFT',left)
from collections import Counter; print(Counter(o['op'] for o in ops))
