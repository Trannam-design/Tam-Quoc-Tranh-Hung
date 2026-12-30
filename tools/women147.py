# v1.47 (Nam): women can have several portraits and battle pictures.
# Reads Nam's folder layout (game_data\duel\New folder (3)):  <Tên>/<Tên> - Icon.png, <Tên> - Chân dung[ N].png, <Tên> - Chiến đấu[ N].png
# (no number = default, numbers = extra pictures; sub-folders such as _Gốc are ignored; the folder name = the officer's name in the game).
# Writes: default portrait/battle 400x600 to art/p, art/b and the 112px icon (only for ids given in --newdef, the others keep their picture),
#         768x1152 copies of every picture to art/fp/{id}[_n].webp, art/fb/{id}[_n].webp, battle extras also 400x600 to art/b/{id}_n.webp,
#         const ART_VAR = {id:[portraits, battles]} and ART_FULL in the page.
# usage: python3 women147.py in.html out.html ver folder [--newdef O0001,O0002] [--only O0001,...]
import sys, os, re, json, base64, io
import numpy as np, onnxruntime as ort
from PIL import Image
ort.set_default_logger_severity(3)
sess = ort.InferenceSession('/tmp/fd/rfb320.onnx'); inp = sess.get_inputs()[0].name
def face(im):
    W, H = im.size; sc = min(320 / W, 240 / H); can = Image.new('RGB', (320, 240)); can.paste(im.resize((int(W * sc), int(H * sc))), (0, 0))
    a = (np.asarray(can).astype(np.float32) - 127) / 128; s, b = sess.run(None, {inp: a.transpose(2, 0, 1)[None]}); p = s[0, :, 1]; i = p.argmax()
    return b[0, i] * np.array([320, 240, 320, 240]) / sc if p[i] > .6 else None
def tall(path):
    im = Image.open(path).convert('RGB'); W, H = im.size
    if W / H > 2 / 3 + .01:   # wide: keep the face in the middle
        w = H * 2 / 3; f = face(im); cx = (f[0] + f[2]) / 2 if f is not None else W / 2
        l = min(max(0, cx - w / 2), W - w); im = im.crop((int(l), 0, int(l + w), H))
    elif W / H < 2 / 3 - .01: im = im.crop((0, 0, W, int(W * 1.5)))
    return im
def icon(path, alt=None):
    im = Image.open(path).convert('RGB'); W, H = im.size; f = face(im)
    sq = abs(W - H) < .1 * max(W, H)
    if f is None and sq: f = (W * .285, H * .3, W * .715, H * .6)   # square close-up icon: use it whole
    if f is None: return icon(alt) if alt else None
    if sq and (f[2] - f[0]) / .43 > min(W, H): alt = None
    x1, y1, x2, y2 = f; S = (x2 - x1) / .43; cx = (x1 + x2) / 2; cy = (y1 + y2) / 2
    if S > min(W, H) and alt: return icon(alt)
    S = min(W, H, S); l = min(max(0, cx - S / 2), W - S); t = min(max(0, cy - S * .47), H - S)
    b = io.BytesIO(); im.crop((int(l), int(t), int(l + S), int(t + S))).resize((112, 112), Image.LANCZOS).save(b, 'WEBP', quality=82)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
BUST = {'chest': (3.6, .55), 'neck': (1.75, .3)}   # Nam: v1.68 "từ ngực dưới trở lên", v1.71 "từ phần cổ"; v1.73 both kept, chest = default, switch in game
def bust(path, k='chest'):   # icon cut from a portrait: square = a x face height, top = b x face height above the face
    im = Image.open(path).convert('RGB'); W, H = im.size; f = face(im); a, c = BUST[k]
    x1, y1, x2, y2 = f if f is not None else (W * .35, H * .08, W * .65, H * .25)
    h = y2 - y1; S = min(W, H, h * a); cx = (x1 + x2) / 2
    l = min(max(0, cx - S / 2), W - S); t = min(max(0, y1 - h * c), H - S)
    if k == 'chest' and S < h * a - 1:   # v1.96 (Nam "từ phần ngực dưới trở lên"): close-up, square capped by width -> move it down so it still reaches below the chest, keeping the face
        t = min(max(0, max(y1 - h * c, min(y1 - h * .15, y1 + h * (a - c) - S))), H - S)
    b = io.BytesIO(); im.crop((int(l), int(t), int(l + S), int(t + S))).resize((112, 112), Image.LANCZOS).save(b, 'WEBP', quality=82)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
args = sys.argv[1:]; opt = {}
while '--newdef' in args or '--only' in args:
    for k in ('--newdef', '--only'):
        if k in args: i = args.index(k); opt[k] = set(args[i + 1].split(',')); del args[i:i + 2]
src, dst, ver, root = args
s = open(src, encoding='utf8').read()
i = s.index('window.__TQ_DATA__=') + 19; D, _ = json.JSONDecoder().raw_decode(s[i:])
BYNAME = {o['n']: o['id'] for o in D['officers']['officers'] if o.get('f')}
def jget(name, dflt=None):
    m = re.search(r'const %s = (\{.*?\});' % name, s); return json.loads(m.group(1)) if m else dflt
def jset(name, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % name, s); J = json.dumps(v, ensure_ascii=False, **kw)
    s = s[:m.start(1)] + J + s[m.end(1):] if m else s.replace('const ART_BASE =', f'const {name} = {J};\nconst ART_BASE =', 1)
ic2 = jget('ART_IC2', {})
ic, has, rev, full, var = jget('ART_IC'), jget('ART_HAS'), jget('ART_REV'), jget('ART_FULL', {}), jget('ART_VAR', {})
for d in ('p', 'b', 'fp', 'fb'): os.makedirs(f'art/{d}', exist_ok=True)
NUM = lambda f, lab: (lambda m: (int(m.group(1) or 1)) if m else None)(re.fullmatch(r'.* - %s(?: (\d+))?\.(png|jpe?g|webp)' % lab, f, re.I))
for nm in sorted(os.listdir(root)):
    oid = BYNAME.get(nm); p = os.path.join(root, nm)
    if not oid or not os.path.isdir(p) or ('--only' in opt and oid not in opt['--only']): continue
    fs = os.listdir(p); pick = lambda lab: [os.path.join(p, f) for n, f in sorted((NUM(f, lab), f) for f in fs if NUM(f, lab))]
    I, P, B = pick('Icon')[:1], pick('Chân dung'), pick('Chiến đấu')
    if oid in opt.get('--newdef', set()):
        if P: tall(P[0]).resize((400, 600), Image.LANCZOS).save(f'art/p/{oid}.webp', quality=82)
        if B: tall(B[0]).resize((400, 600), Image.LANCZOS).save(f'art/b/{oid}.webp', quality=82)
        if I: ic[oid] = icon(I[0], P[0] if P else None) or ic.get(oid)
        elif P: ic[oid] = bust(P[0])
        if P: ic2[oid] = bust(P[0], 'neck')
        has[oid] = ''.join(c for c in 'pb' if c in has.get(oid, '') + ('p' if P else '') + ('b' if B else ''))
    for k, L in (('p', P), ('b', B)):
        for n, f in enumerate(L):
            sfx = '' if n == 0 else f'_{n + 1}'; im = tall(f)
            src = Image.open(f).convert('RGB')
            if n and src.width / src.height > .8:   # wide/square extra: full view shows it whole (viewer uses contain)
                src.thumbnail((1152, 1152), Image.LANCZOS); src.save(f'art/f{k}/{oid}{sfx}.webp', quality=78)
            else: im.resize((768, 1152), Image.LANCZOS).save(f'art/f{k}/{oid}{sfx}.webp', quality=78)
            if k == 'b' and n: im.resize((400, 600), Image.LANCZOS).save(f'art/b/{oid}{sfx}.webp', quality=82)
    full[oid] = ''.join(c for c in 'pb' if c in full.get(oid, '') + ('p' if P else '') + ('b' if B else ''))
    var[oid] = [len(P), len(B)]; rev[oid] = rev.get(oid, 1) + 1
    print(oid, nm, len(I), len(P), len(B))
jset('ART_IC', ic, separators=(',', ':')); jset('ART_IC2', ic2, separators=(',', ':')); jset('ART_HAS', has); jset('ART_REV', rev)
jset('ART_FULL', full, separators=(',', ':')); jset('ART_VAR', var, separators=(',', ':'))
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf8').write(s)
