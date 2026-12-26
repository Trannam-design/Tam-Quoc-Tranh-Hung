# v1.74 after women147: face positions (FACE_POS, tools/dat164/faces.json) for the new women's portraits. Icons are done by tools/icons168.py.
# usage: python3 tools/w174/post.py in.html out.html IDS
import sys, re, json
from PIL import Image
code = open('tools/women147.py', encoding='utf8').read(); ns = {}; exec(code[:code.index('args = sys.argv[1:]')], ns)
src, dst, ids = sys.argv[1:4]
s = open(src, encoding='utf8').read()
def jget(n): return json.loads(re.search(r'const %s = (\{.*?\});' % n, s).group(1))
def jset(n, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % n, s); s = s[:m.start(1)] + json.dumps(v, ensure_ascii=False, **kw) + s[m.end(1):]
VAR, FULL = jget('ART_VAR'), jget('ART_FULL'); FP = jget('FACE_POS'); miss = []
for oid in ids.split(','):
    out = []
    for n in range(VAR[oid][0]):
        f = f'art/fp/{oid}_{n + 1}.webp' if n else f"art/{'f' if 'p' in FULL.get(oid, '') else ''}p/{oid}.webp"
        im = Image.open(f).convert('RGB'); W, H = im.size; b = ns['face'](im)
        if b is None: miss.append(f); continue
        x1, y1, x2, y2 = b; out.append([n, round((x1 + x2) / 2 / W, 2), round((y1 + y2) / 2 / H, 2), round((y2 - y1) / H, 2), round(W / H, 2)])
    FP[oid] = out
jset('FACE_POS', FP, separators=(',', ':'))
json.dump(FP, open('tools/dat164/faces.json', 'w'), separators=(',', ':'))
open(dst, 'w', encoding='utf8').write(s); print('no face:', miss)
