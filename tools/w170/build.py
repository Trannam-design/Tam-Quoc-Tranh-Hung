import json,sys,os,collections,shutil
sys.path.insert(0,'/tmp/w15'); from plan import PLAN; from gsplit import boxes
from PIL import Image
R='/mnt/user-data/uploads/07. Tam quốc tranh hùng/game_data/duel/New folder (3)/Nữ/'
OUT='/tmp/w15/set'; shutil.rmtree(OUT,ignore_errors=True)
MAP=[]  # (folder, source file, box or None, new name)
for f,d in PLAN.items():
    fs=sorted(x for x in os.listdir(R+f) if x.endswith('.png'))
    def find(x):
        m=[n for n in fs if n[:-4]==x] or [n for n in fs if len(x)==8 and n.startswith(x) and '(1)' not in n]
        return m[0]
    os.makedirs(f'{OUT}/{f}',exist_ok=True)
    for k,lab in (('P','Chân dung'),('B','Chiến đấu')):
        n=0
        for x in d[k]:
            sheet=x.endswith('*'); src=find(x.rstrip('*')); bx=boxes(R+f+'/'+src)
            if sheet!=(len(bx)>1): print('CHECK',f,src,len(bx))
            parts=bx if sheet else [None]
            for b in parts:
                n+=1; name=f'{f} - {lab}{"" if n==1 else " "+str(n)}'
                im=Image.open(R+f+'/'+src).convert('RGB')
                if b: im=im.crop(tuple(int(v) for v in b))
                im.save(f'{OUT}/{f}/{name}.jpg',quality=93)
                MAP.append((f,src,[int(v) for v in b] if b else None,name))
    if d.get('I'):
        src=find(d['I']); Image.open(R+f+'/'+src).convert('RGB').save(f'{OUT}/{f}/{f} - Icon.jpg',quality=93); MAP.append((f,src,None,f'{f} - Icon'))
    print(f,len(os.listdir(f'{OUT}/{f}')))
json.dump(MAP,open('/tmp/w15/map.json','w'),ensure_ascii=False,indent=0)
