# v2.07 (2026-12-31): 6 more battle pictures Nam put in image\Nữ\Tập Thị after v2.06 (all battlefield); "chính hơn hơn" = default battle,
# old default = battle 2, then "chính hơn", "Chính", the 3 uuid files. Portraits and icon (portrait 4) unchanged. Same card/full as tools/w206.
# usage: python3 tools/w207/build.py in.html out.html <image\Nữ staged dir>
import json, sys, os, re
from PIL import Image
src, dst, A = sys.argv[1:4]
here = os.path.dirname(__file__)
s = open(src, encoding='utf8').read()
i = s.index('window.__TQ_DATA__=') + 19; D, _ = json.JSONDecoder().raw_decode(s[i:])
BY = {o['n']: o['id'] for o in D['officers']['officers'] if o.get('f')}
def jget(n): return json.loads(re.search(r'const %s = (\{.*?\});' % n, s).group(1))
def jset(n, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % n, s); s = s[:m.start(1)] + json.dumps(v, ensure_ascii=False, **kw) + s[m.end(1):]
VAR, FULL, REV = jget('ART_VAR'), jget('ART_FULL'), jget('ART_REV')
code = open('tools/women147.py', encoding='utf8').read(); ns = {}; exec(code[:code.index('args = sys.argv[1:]')], ns)
face = ns['face']
def card(im):
    W, H = im.size
    if W / H > 2 / 3 + .01:
        w = H * 2 / 3; f = face(im); cx = (f[0] + f[2]) / 2 if f is not None else W / 2
        l = min(max(0, cx - w / 2), W - w); im = im.crop((int(l), 0, int(l + w), H))
    elif W / H < 2 / 3 - .01: im = im.crop((0, 0, W, int(W * 1.5)))
    return im.resize((400, 600), Image.LANCZOS)
def full(im):
    W, H = im.size
    if abs(W / H - 2 / 3) <= .01: return im.resize((768, 1152), Image.LANCZOS)
    sc = min(1152 / W, 1152 / H) if W / H > 2 / 3 else 1152 / H
    return im.resize((max(1, round(W * sc)), max(1, round(H * sc))), Image.LANCZOS)
f, oid = 'Tập Thị', 'O0818'
L = ['chính hơn hơn.png', 'Tập Thị - Chiến đấu.png', 'chính hơn.png', 'Chính.png', '113ca799-3760-46d5-bba7-1bc88b690880.png',
     '7ad9a82b-d601-420b-86ab-5d2c1d94fbf1.png', 'e0f1a6cf-44a6-4b94-8b01-dea63169d64f.png']
MAP = []
for n, fn in enumerate(L):
    im = Image.open(f'{A}/{f}/{fn}').convert('RGB'); sfx = f'_{n + 1}' if n else ''
    full(im).save(f'art/fb/{oid}{sfx}.webp', quality=78); card(im).save(f'art/b/{oid}{sfx}.webp', quality=82)
    MAP.append((f, fn, f'{f} - Chiến đấu{"" if n == 0 else " %d" % (n + 1)}.png'))
VAR[oid] = [VAR[oid][0], len(L)]; REV[oid] = REV.get(oid, 1) + 1
jset('ART_VAR', VAR, separators=(',', ':')); jset('ART_REV', REV)
json.dump(MAP, open(os.path.join(here, 'map.json'), 'w'), ensure_ascii=False, indent=0)
open(dst, 'w', encoding='utf8').write(s)
