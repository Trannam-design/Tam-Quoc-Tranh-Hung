# v2.06 (Nam 2026-12-31 "Update các ảnh nữ tướng mới, thay các icon cắt ra từ các ảnh chân dung"): 11 women, new pictures from image\Nữ.
# files.json = each folder's distinct files (duplicates by hash left out); SETS index into it, '@O0765_2' = existing art/fp picture.
# First = default ("chính", "chính hơn" wins, "cd và icon" = default + icon); the old default comes second. Battlefield background = battle picture.
# usage: python3 tools/w206/build.py in.html out.html <image\Nữ staged dir>   (card/full as tools/w191/build.py)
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
F = json.load(open(os.path.join(here, 'files.json'), encoding='utf8'))
R = lambda a, b: list(range(a, b + 1))
SETS = {
 'Đổng Bạch': dict(p=[14, 21, 0, 1, 2, 3, 11, 12, 16, 19], b=[15, 20, 4, 5, 6, 7, 8, 9, 10, 13, 17, 18]),
 'Lưu Phu Nhân': dict(p=[22, 17] + R(0, 7) + R(9, 14) + [21, 23, 24] + R(26, 30), b=[25, 16, 8, 15, 18, 19, 20]),
 'Mi Phu Nhân': dict(p=[12, 11] + R(0, 6), b=[13, 10, 7, 8, 9]),
 'Ngô Hiện': dict(p=[21] + R(0, 17), b=[20, 18, 19]),
 'Tập Thị': dict(p=[4, 0, 1, 2, 5, 6], b=[3]),
 'Thái Uyển': dict(p=[7, 4, 0, 6, 9, 10], b=[8, 3, 1, 2, 5, 11, 12]),
 'Thanh Hà Công Chúa': dict(p=[13, 15, 0, 1, 9, 10, 11, 12], b=[14] + R(2, 8)),
 'Trâu Thị': dict(p=[9, 8, 0, 2, 3, 4, 5, 6, 13], b=[10, 7, 1, 11, 12]),
 'Trương Xuân Hoa': dict(p=[17, 15] + R(0, 9) + [18], b=[19, 14, 10, 11, 12, 13, 16]),
 'Trương Xương Bồ': dict(p=[11, 21, 0, 1, 2, 3, 4], b=[23, 20] + R(5, 10) + R(12, 19) + [22]),
 'Vương Dị': dict(p=[13, 12, '@O0765_2', '@O0765_3', '@O0765_4', 11, 0, 1, 2, 3, 9], b=[14, 10, 4, 5, 6, 7]),
}
MAP = []
for f, d in SETS.items():
    oid = BY[f]; ims = {}
    for k in 'pb':   # load everything first: '@' entries read files this loop overwrites
        for x in d[k]: ims[(k, x)] = Image.open(f'art/fp/{x[1:]}.webp' if isinstance(x, str) else f'{A}/{f}/{F[f][x]}').convert('RGB')
    for k, lab in (('p', 'Chân dung'), ('b', 'Chiến đấu')):
        for n, x in enumerate(d[k]):
            im = ims[(k, x)]; sfx = f'_{n + 1}' if n else ''
            full(im).save(f'art/f{k}/{oid}{sfx}.webp', quality=78)
            if n == 0 or k == 'b': card(im).save(f'art/{k}/{oid}{sfx}.webp', quality=82)
            if not isinstance(x, str): MAP.append((f, F[f][x], f'{f} - {lab}{"" if n == 0 else " %d" % (n + 1)}{os.path.splitext(F[f][x])[1]}'))
    VAR[oid] = [len(d['p']), len(d['b'])]; FULL[oid] = 'pb'; REV[oid] = REV.get(oid, 1) + 1
    print(f, oid, VAR[oid])
jset('ART_VAR', VAR, separators=(',', ':')); jset('ART_FULL', FULL, separators=(',', ':')); jset('ART_REV', REV)
json.dump(MAP, open(os.path.join(here, 'map.json'), 'w'), ensure_ascii=False, indent=0)
open(dst, 'w', encoding='utf8').write(s)
# then: tools/icons168.py (PICK v2.06 block), tools/w174/post.py for the 11 ids (FACE_POS). PC renames: tools/w206/map.json.
