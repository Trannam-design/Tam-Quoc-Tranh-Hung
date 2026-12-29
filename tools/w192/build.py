# v1.92 (Nam 2026-12-29): old "Chính" files still in image\Nữ -> defaults. Tào Hoa portrait 2, Địch Tố portrait 17 + battle 6 ("Chiến đấu chính").
# usage: python3 tools/w192/build.py in.html out.html <image\Nữ staged dir>
import json, sys, os, re, shutil
from PIL import Image
src, dst, A = sys.argv[1:4]
s = open(src, encoding='utf8').read()
def jget(n): return json.loads(re.search(r'const %s = (\{.*?\});' % n, s).group(1))
def jset(n, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % n, s); s = s[:m.start(1)] + json.dumps(v, ensure_ascii=False, **kw) + s[m.end(1):]
VAR, REV, IC, IC2 = jget('ART_VAR'), jget('ART_REV'), jget('ART_IC'), jget('ART_IC2')
code = open('tools/w191/build.py', encoding='utf8').read()
code2 = open('tools/women147.py', encoding='utf8').read(); g = {}; exec(code2[:code2.index('args = sys.argv[1:]')], g); bust, face = g['bust'], g['face']
w191 = {}; exec('from PIL import Image\nface=None\n' + code[code.index('def card(im):'):code.index('def put(')], w191); w191['face'] = face
card, full = w191['card'], w191['full']
def fn(oid, k, n, card_=False): return f'art/{k if card_ else "f" + k}/{oid}{"_%d" % (n + 1) if n else ""}.webp'
# (oid, kind, slot that becomes default, source file used for the new default)
JOBS = [('O0042', 'p', 1, 'Tào Hoa/Chính.png'), ('O0983', 'p', 16, 'Địch Tố/Chính.png'), ('O0983', 'b', 5, 'Địch Tố/Địch Tố - Chiến đấu chính.png')]
for oid, k, j, f in JOBS:
    n = VAR[oid][0 if k == 'p' else 1]
    order = [j] + [x for x in range(n) if x != j]          # new slot i <- old slot order[i]
    tmp = f'/tmp/w192_{oid}_{k}'; os.makedirs(tmp, exist_ok=True)
    for x in range(n):
        shutil.copy(fn(oid, k, x), f'{tmp}/f{x}.webp')
        if k == 'b' or x == 0: shutil.copy(fn(oid, k, x, True), f'{tmp}/c{x}.webp')
    for i, x in enumerate(order):
        if i == 0:
            im = Image.open(f'{A}/{f}').convert('RGB')
            full(im).save(fn(oid, k, 0), quality=78); card(im).save(fn(oid, k, 0, True), quality=82)
        else:
            shutil.copy(f'{tmp}/f{x}.webp', fn(oid, k, i))
            if k == 'b': shutil.copy(f'{tmp}/c{x}.webp', fn(oid, k, i, True))
            elif x == 0: pass  # old default card picture no longer used for extras (portrait extras have no card file)
    REV[oid] = REV.get(oid, 1) + 1
    if k == 'p': IC[oid] = bust(fn(oid, 'p', 0)); IC2[oid] = bust(fn(oid, 'p', 0), 'neck')
jset('ART_REV', REV); jset('ART_IC', IC, separators=(',', ':')); jset('ART_IC2', IC2, separators=(',', ':'))
open(dst, 'w', encoding='utf8').write(s)
