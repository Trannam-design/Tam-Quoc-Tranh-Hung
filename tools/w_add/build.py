# usage: python3 tools/w_add/build.py in.html out.html <new-files json (device paths)> <staged root> <set dir>
# Cuts/copies the new pictures into <set dir>/<folder>/<name>.jpg named after the woman's existing ones, appends them to the game
# (art/fp + art/fb + art/b extras, ART_VAR, ART_FULL, ART_REV) and writes map.json (folder, source file, box, new name).
import json, sys, os, re, shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../w170')); sys.path.insert(0, os.path.dirname(__file__))
from plan import PLAN, CUT; from gsplit import boxes
from PIL import Image
src, dst, lst, R, OUT = sys.argv[1:6]
s = open(src, encoding='utf8').read()
i = s.index('window.__TQ_DATA__=') + 19; D, _ = json.JSONDecoder().raw_decode(s[i:])
BY = {o['n']: o['id'] for o in D['officers']['officers'] if o.get('f')}
def jget(n): return json.loads(re.search(r'const %s = (\{.*?\});' % n, s).group(1))
def jset(n, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % n, s); s = s[:m.start(1)] + json.dumps(v, ensure_ascii=False, **kw) + s[m.end(1):]
VAR, FULL, REV = jget('ART_VAR'), jget('ART_FULL'), jget('ART_REV')
code = open('tools/women147.py', encoding='utf8').read(); ns = {}; exec(code[:code.index('args = sys.argv[1:]')], ns); tall = ns['tall']
new = {}
for p in json.load(open(lst)):
    f, n = p.split('\\')[-2:]; new.setdefault(f, []).append(n)
shutil.rmtree(OUT, ignore_errors=True); MAP = []
for f, d in PLAN.items():
    oid = BY[f]; fs = sorted(new[f], key=lambda x: (len(x), x)); os.makedirs(f'{OUT}/{f}', exist_ok=True)
    np_, nb_ = VAR.get(oid, [1, 1])
    for k, lab in (('P', 'Chân dung'), ('B', 'Chiến đấu')):
        n0 = np_ if k == 'P' else nb_; n = n0
        for x in d[k]:
            idx, sel = (x, None) if isinstance(x, int) else x
            fn = fs[idx]; path = f'{R}/{f}/{fn}'; im = Image.open(path).convert('RGB')
            if sel is None: parts = [None]
            else:
                key = fn[:8]; bx = CUT.get(key) or [[int(v) for v in b] for b in boxes(path)]; parts = [bx[j] for j in sel]
            for b in parts:
                n += 1; name = f'{f} - {lab} {n}'; pc = im.crop(tuple(b)) if b else im
                pc.save(f'{OUT}/{f}/{name}.jpg', quality=93); MAP.append((f, fn, list(b) if b else None, name))
                kk = 'p' if k == 'P' else 'b'; sfx = f'_{n}'; fpth = f'{OUT}/{f}/{name}.jpg'
                if pc.width / pc.height > .8:
                    t = pc.copy(); t.thumbnail((1152, 1152), Image.LANCZOS); t.save(f'art/f{kk}/{oid}{sfx}.webp', quality=78)
                else: tall(fpth).resize((768, 1152), Image.LANCZOS).save(f'art/f{kk}/{oid}{sfx}.webp', quality=78)
                if kk == 'b': tall(fpth).resize((400, 600), Image.LANCZOS).save(f'art/b/{oid}{sfx}.webp', quality=82)
        if k == 'P': np_ = n
        else: nb_ = n
    VAR[oid] = [np_, nb_]; FULL[oid] = 'pb'; REV[oid] = REV.get(oid, 1) + 1
    print(oid, f, VAR[oid])
jset('ART_VAR', VAR, separators=(',', ':')); jset('ART_FULL', FULL, separators=(',', ':')); jset('ART_REV', REV)
json.dump(MAP, open(os.path.join(os.path.dirname(__file__), 'map.json'), 'w'), ensure_ascii=False, indent=0)
open(dst, 'w', encoding='utf8').write(s)
