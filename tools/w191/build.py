# v1.91 (Nam 2026-12-29): new pictures for Thái Phu Nhân and Đường Cơ in image\Nữ; "chính" = default, "Chính hơn" beats "Chính".
# usage: python3 tools/w191/build.py in.html out.html <image\Nữ staged dir>   (card/full rules as tools/w190/build.py)
import json, sys, os, re
from PIL import Image
src, dst, A = sys.argv[1:4]
s = open(src, encoding='utf8').read()
i = s.index('window.__TQ_DATA__=') + 19; D, _ = json.JSONDecoder().raw_decode(s[i:])
BY = {o['n']: o['id'] for o in D['officers']['officers'] if o.get('f')}
def jget(n): return json.loads(re.search(r'const %s = (\{.*?\});' % n, s).group(1))
def jset(n, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % n, s); s = s[:m.start(1)] + json.dumps(v, ensure_ascii=False, **kw) + s[m.end(1):]
VAR, FULL, REV, IC, IC2 = jget('ART_VAR'), jget('ART_FULL'), jget('ART_REV'), jget('ART_IC'), jget('ART_IC2')
code = open('tools/women147.py', encoding='utf8').read(); ns = {}; exec(code[:code.index('args = sys.argv[1:]')], ns)
face, bust = ns['face'], ns['bust']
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
def put(oid, k, n, im):
    sfx = f'_{n + 1}' if n else ''
    full(im).save(f'art/f{k}/{oid}{sfx}.webp', quality=78)
    if n == 0 or k == 'b': card(im).save(f'art/{k}/{oid}{sfx}.webp', quality=82)
# new order: first = new default; the old default file comes second
SETS = {
 'Thái Phu Nhân': dict(p=['CHính.png', 'Thái Phu Nhân - Chân dung.png', '5.png', '6.png', '7.png', '8.png', '9.png'],
                       b=['CĐ chính.png', 'Thái Phu Nhân - Chiến đấu.png', '1.png', '2.png', '3.png', '4.png']),
 'Đường Cơ': dict(p=['Chính hơn.png', 'Đường Cơ - Chân dung.jpg', '2.png', '3.png', '4.png', '5.png', 'Chính.png'],
                  b=['cđ chính.png', 'Đường Cơ - Chiến đấu.jpg', '7.png', '8.png', '9.png', '10.png']),
}
MAP = []
for f, d in SETS.items():
    oid = BY[f]
    for k, lab in (('p', 'Chân dung'), ('b', 'Chiến đấu')):
        for n, fn in enumerate(d[k]):
            put(oid, k, n, Image.open(f'{A}/{f}/{fn}').convert('RGB'))
            MAP.append((f, fn, f'{f} - {lab}{"" if n == 0 else " %d" % (n + 1)}{os.path.splitext(fn)[1]}'))
    VAR[oid] = [len(d['p']), len(d['b'])]; FULL[oid] = 'pb'; REV[oid] = REV.get(oid, 1) + 1
    IC[oid] = bust(f'art/fp/{oid}.webp'); IC2[oid] = bust(f'art/fp/{oid}.webp', 'neck')
jset('ART_VAR', VAR, separators=(',', ':')); jset('ART_FULL', FULL, separators=(',', ':')); jset('ART_REV', REV)
jset('ART_IC', IC, separators=(',', ':')); jset('ART_IC2', IC2, separators=(',', ':'))
json.dump(MAP, open(os.path.join(os.path.dirname(__file__), 'map.json'), 'w'), ensure_ascii=False, indent=0)
open(dst, 'w', encoding='utf8').write(s)
