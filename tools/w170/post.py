# v1.70 after women147: chest-up icons from given pictures + face positions (FACE_POS) for the new portraits.
# usage: python3 tools/w170/post.py in.html out.html "<Trương Tinh Nguyệt - Chân dung>" "<Thái Diễm - Chân dung 6>" IDS
import sys, re, json
from PIL import Image
code = open('tools/women147.py', encoding='utf8').read(); ns = {}; exec(code[:code.index('args = sys.argv[1:]')], ns)
src, dst, ttn_icon, td6, ids = sys.argv[1:6]
s = open(src, encoding='utf8').read()
def jget(n): return json.loads(re.search(r'const %s = (\{.*?\});' % n, s).group(1))
def jset(n, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % n, s); s = s[:m.start(1)] + json.dumps(v, ensure_ascii=False, **kw) + s[m.end(1):]
IC = jget('ART_IC')
IC['O1031'] = ns['bust'](ttn_icon)   # Trương Tinh Nguyệt: her Icon file is a face close-up (no chest) -> chest up from her default portrait
IC['O0029'] = ns['bust'](td6)        # Thái Diễm: Nam 2026-12-25 "Lấy ảnh thái diễm 6 chân dung là icon"
jset('ART_IC', IC, separators=(',', ':'))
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
