# v1.90 (Nam 2026-12-29): "Lục Úc Sinh cắt ảnh bị lỗi, tôi mới bổ sung thêm ảnh, hãy update và sửa lại tên,
# các ảnh ghi chính thì thay làm ảnh chính đồng thời cắt thay icon tương ứng"
# usage: python3 tools/w190/build.py in.html out.html <staged root = .../07. Tam quốc tranh hùng> <set dir>
# 1. Narrow pictures (thinner than 2:3) were cut to 2:3 from the top, losing the lower half (Lục Úc Sinh's sheet panels).
#    Full views (art/fp, art/fb) now keep the whole picture; only the small card picture (art/p, art/b, 400x600) is a 2:3 crop.
#    Lục Úc Sinh rebuilt from her files + the 2 green sheets (16 portraits) that had been put aside as "trùng".
# 2. New files appended after each woman's pictures (PLAN). 3. Bộ Luyện Sư portrait 14 replaced by Nam's edit.
# 4. Files named "... chính" become the default picture (MAIN); the icons are cut again from the new default portrait.
import json, sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../w170'))
from gsplit import boxes
from PIL import Image
src, dst, R, OUT = sys.argv[1:5]
A = f'{R}/image/Nữ'; B = f'{R}/game_data/duel/New folder (3)/Nữ'
s = open(src, encoding='utf8').read()
i = s.index('window.__TQ_DATA__=') + 19; D, _ = json.JSONDecoder().raw_decode(s[i:])
BY = {o['n']: o['id'] for o in D['officers']['officers'] if o.get('f')}
def jget(n): return json.loads(re.search(r'const %s = (\{.*?\});' % n, s).group(1))
def jset(n, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % n, s); s = s[:m.start(1)] + json.dumps(v, ensure_ascii=False, **kw) + s[m.end(1):]
VAR, FULL, REV, IC, IC2 = jget('ART_VAR'), jget('ART_FULL'), jget('ART_REV'), jget('ART_IC'), jget('ART_IC2')
code = open('tools/women147.py', encoding='utf8').read(); ns = {}; exec(code[:code.index('args = sys.argv[1:]')], ns)
face, bust = ns['face'], ns['bust']

def card(im):   # 400x600 picture for cards and lists: 2:3 crop (wide: face in the middle, narrow: from the top)
    W, H = im.size
    if W / H > 2 / 3 + .01:
        w = H * 2 / 3; f = face(im); cx = (f[0] + f[2]) / 2 if f is not None else W / 2
        l = min(max(0, cx - w / 2), W - w); im = im.crop((int(l), 0, int(l + w), H))
    elif W / H < 2 / 3 - .01: im = im.crop((0, 0, W, int(W * 1.5)))
    return im.resize((400, 600), Image.LANCZOS)
def full(im):   # full view: the whole picture (viewer uses contain), 768x1152 when it is about 2:3
    W, H = im.size
    if abs(W / H - 2 / 3) <= .01: return im.resize((768, 1152), Image.LANCZOS)
    t = im.copy(); sc = min(1152 / W, 1152 / H) if W / H > 2 / 3 else 1152 / H
    return t.resize((max(1, round(W * sc)), max(1, round(H * sc))), Image.LANCZOS)
def put(oid, k, n, im):   # n = 0 default
    sfx = f'_{n + 1}' if n else ''
    full(im).save(f'art/f{k}/{oid}{sfx}.webp', quality=78)
    if n == 0 or k == 'b': card(im).save(f'art/{k}/{oid}{sfx}.webp', quality=82)
def load(p): return Image.open(p).convert('RGB')
def art(oid, k, n):   # current full picture n of a woman (from the repo)
    return load(f'art/f{k}/{oid}{"_%d" % (n + 1) if n else ""}.webp')
os.makedirs(OUT, exist_ok=True); MAP = []; TOUCH = set()

# 1. Lục Úc Sinh
oid = BY['Lục Úc Sinh']; f = 'Lục Úc Sinh'; os.makedirs(f'{OUT}/{f}', exist_ok=True)
nm = lambda lab, n: f'{f} - {lab}{"" if n == 1 else " %d" % n}.png'
P = [load(f'{A}/{f}/{nm("Chân dung", n)}') for n in range(1, 17)]
Bt = [load(f'{A}/{f}/{nm("Chiến đấu", n)}') for n in range(1, 17)]
for sh in ('trùng 1', 'trùng 2'):
    p = f'{B}/{f}/_Gốc/{sh}.png'; im = load(p)
    for b in sorted(boxes(p), key=lambda b: (b[1] > im.height / 2, b[0])):   # row by row, left to right
        pc = im.crop(tuple(int(v) for v in b)); P.append(pc); n = len(P)
        pc.save(f'{OUT}/{f}/{nm("Chân dung", n)}'); MAP.append(('new', f, f'_Gốc/{sh}.png', nm('Chân dung', n)))
for n, im in enumerate(P): put(oid, 'p', n, im)
for n, im in enumerate(Bt): put(oid, 'b', n, im)
VAR[oid] = [len(P), len(Bt)]; TOUCH.add(oid)

# 2. new files (index = position in the folder's new files sorted by (name length, name)); root A = image\Nữ, B = New folder (3)\Nữ
PLAN = {
 'Đổng Quý Nhân': dict(root='A', P=list(range(15)), B=[], DUP=['13.png', '14.png', '15.png', '16.png', '17.png', '18.png', '19.png']),
 'Tân Hiến Anh': dict(root='A', P=list(range(6, 18)), B=[0, 1, 2, 3, 4, 5]),
 'Bào Tam Nương': dict(root='B', P=list(range(9)), B=[]),
 'Biện Phu Nhân': dict(root='B', P=list(range(12)), B=[]),
 'Công Tôn Nguyệt': dict(root='B', P=list(range(6)), B=[], DUP=['Untitled.png', 'Untitled 1.png']),   # = Biện Phu Nhân 4.png, 5.png
 'Đại Kiều': dict(root='B', P=list(range(5)), B=[]),
 'Đỗ Thị': dict(root='B', P=list(range(23)), B=[]),
 'Tôn Lỗ Dục': dict(root='B', P=list(range(7)), B=[]),
 'Tôn Thị': dict(root='B', P=[0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12], B=[], DUP=['4.png']),   # 4.png = 1.png
}
NEW = json.load(open(os.path.join(os.path.dirname(__file__), 'new.json'), encoding='utf8'))
for f, d in PLAN.items():
    oid = BY[f]; root = A if d['root'] == 'A' else B
    fs = sorted([x for x in NEW[f] if f != 'Đổng Quý Nhân' or x not in d['DUP']], key=lambda x: (len(x), x))   # the 7 copies in Đổng Quý Nhân were never part of the list
    np_, nb_ = VAR[oid]
    for k, lab, L in (('p', 'Chân dung', d['P']), ('b', 'Chiến đấu', d['B'])):
        n = np_ if k == 'p' else nb_
        for idx in L:
            fn = fs[idx]; im = load(f'{root}/{f}/{fn}'); put(oid, k, n, im); n += 1
            MAP.append(('ren', f, d['root'], fn, f'{f} - {lab} {n}{os.path.splitext(fn)[1]}'))
        if k == 'p': np_ = n
        else: nb_ = n
    for x in d.get('DUP', []): MAP.append(('dup', f, d['root'], x))
    VAR[oid] = [np_, nb_]; TOUCH.add(oid)

# 3. Bộ Luyện Sư portrait 14 = Nam's edited file in image\Nữ
oid = BY['Bộ Luyện Sư']; put(oid, 'p', 13, load(f'{A}/Bộ Luyện Sư/Bộ Luyện Sư - Chân dung 14.png')); TOUCH.add(oid)
MAP.append(('upd', 'Bộ Luyện Sư', 'Bộ Luyện Sư - Chân dung 14.png'))

# 4. "chính" = new default. order = new list of old positions (('p', i) / ('b', i), 0 = old default); new default from Nam's file
MAIN = {
 'Cam Phu Nhân': dict(p=[2, 1, 0, 3, 4, 5, 6], b=[4, 1, 2, 3, 0, 5, 6, 7]),
 'Ngô Quốc Thái': dict(p=[3, 1, 2, 0], b=[5, 1, 2, 3, 4, 0, 6, 7, 8, 9, 10, 11, 12]),
 # Tôn Lỗ Ban: portrait 9 = default; "Chân dung 2" is a battle picture (Nam: "Chiến đấu chính") = default battle
 'Tôn Lỗ Ban': dict(p=[8, 2, 3, 4, 5, 6, 7, 0, 9, 10, 11], b=[('p', 1), 0]),
}
MAINF = {'p': 'Chân dung chính.png', 'b': 'Chiến đấu chính.png'}
for f, d in MAIN.items():
    oid = BY[f]; old = {k: [art(oid, k, n) for n in range(VAR[oid][0 if k == 'p' else 1])] for k in 'pb'}
    for k in 'pb':
        new = [old[x[0]][x[1]] if isinstance(x, tuple) else old[k][x] for x in d[k]]
        new[0] = load(f'{A}/{f}/{f} - {MAINF[k]}')
        for n, im in enumerate(new): put(oid, k, n, im)
        for n in range(len(new), len(old[k])):   # list got shorter: drop the extra file name from use (file stays)
            pass
    VAR[oid] = [len(d['p']), len(d['b'])]
    IC[oid] = bust(f'art/fp/{oid}.webp'); IC2[oid] = bust(f'art/fp/{oid}.webp', 'neck'); TOUCH.add(oid)
    MAP.append(('main', f))

for oid in TOUCH: FULL[oid] = 'pb'; REV[oid] = REV.get(oid, 1) + 1
jset('ART_VAR', VAR, separators=(',', ':')); jset('ART_FULL', FULL, separators=(',', ':')); jset('ART_REV', REV)
jset('ART_IC', IC, separators=(',', ':')); jset('ART_IC2', IC2, separators=(',', ':'))
json.dump(MAP, open(os.path.join(os.path.dirname(__file__), 'map.json'), 'w'), ensure_ascii=False, indent=0)
open(dst, 'w', encoding='utf8').write(s); print(sorted(TOUCH))
