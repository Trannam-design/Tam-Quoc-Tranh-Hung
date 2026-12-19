# Nam's art packs (map.json from scan2.py) -> art/p, art/b 400x600 webp, icons 112 webp
# square 768 sources: 2:3 crop centred on the face (YuNet); separator lines trimmed first
import sys, json, os, re, numpy as np, cv2
from PIL import Image
mp, html, out = sys.argv[1:4]
d = json.load(open(mp))
s = open(os.environ.get('BASE_HTML') or html, encoding='utf-8').read()
has = json.loads(re.search(r'const ART_HAS = (\{[^}]*\})', s).group(1))
haveIc = set(re.findall(r'"(O\d{4})":"data:image', s[s.index('const ART_IC = {'):s.index('const ART_HAS')]))
best = {}; bad = []
def ok(path):
    try: Image.open(path).convert('RGB'); return True
    except Exception: bad.append(path); return False
for r in d['items']:
    if '/TamQuoc_' in r['path'] and not os.environ.get('WOMEN'): continue   # women set: only with WOMEN=1 (Nam OK 06:33)
    if not ok(r['path']): continue
    k = (r['id'], r['k'])
    if k not in best or r['mt'] > best[k]['mt']: best[k] = r
import onnxruntime as ort
ort.set_default_logger_severity(3)
sess = ort.InferenceSession(sys.argv[4] if len(sys.argv) > 4 else '/tmp/fd/rfb320.onnx'); inp = sess.get_inputs()[0].name
def face_x(im):
    # UltraFace RFB-320: largest-confidence face, centre as fractions of the picture
    W, H = im.size; sc = min(320 / W, 240 / H); nw, nh = int(W * sc), int(H * sc)
    can = Image.new('RGB', (320, 240)); can.paste(im.resize((nw, nh)), (0, 0))
    x = ((np.asarray(can).astype(np.float32) - 127) / 128).transpose(2, 0, 1)[None]
    c, bx = sess.run(None, {inp: x}); pr = c[0, :, 1]; i = pr.argmax()
    if pr[i] < .5: return None
    b = bx[0, i] * np.array([320, 240, 320, 240]) / sc
    return (b[0] + b[2]) / 2 / W, (b[1] + b[3]) / 2 / H, (b[2] - b[0]) / W, float(pr[i]), b[1] / H
def seams(prof):
    # bright 1-6px separator lines anywhere -> cut points
    out = []; n = len(prof); i = 0
    while i < n:
        if prof[i] > 185:
            j = i
            while j < n and prof[j] > 185: j += 1
            lo, hi = prof[max(0, i - 12):max(0, i - 3)], prof[min(n, j + 3):min(n, j + 12)]
            if j - i <= 8 and len(lo) and len(hi) and prof[i:j].mean() > max(lo.mean(), hi.mean()) + 40: out.append((i, j))
            i = j
        else: i += 1
    return out
def biggest(n, cuts):
    segs, st = [], 0
    for i, j in cuts: segs.append((st, i)); st = j
    segs.append((st, n)); return max(segs, key=lambda x: x[1] - x[0])
def content(im):
    a = np.asarray(im).astype(np.float32); H, W = a.shape[:2]; mn = a.min(2)
    cx = seams(mn.mean(0))
    # panel joins that are not bright lines: a sharp jump between two neighbouring columns
    dx = np.abs(np.diff(a.mean(2), axis=1)).mean(0)
    md = np.median(dx)
    for x in range(int(W * .15), int(W * .88)):
        if dx[x] > 6 * md and dx[x] == dx[max(0, x - 6):x + 7].max() and dx[x] > 18: cx.append((x, x + 1))
    cx.sort()
    y0, y1 = biggest(H, seams(mn.mean(1))); x0, x1 = biggest(W, cx)
    im = im.crop((x0 + (3 if x0 else 0), y0 + (3 if y0 else 0), x1 - (3 if x1 < W else 0), y1 - (3 if y1 < H else 0)))
    # blurred or flat padding: keep the sharp area
    g = np.asarray(im.convert('L')).astype(np.float32); lap = np.abs(cv2.Laplacian(g, cv2.CV_32F))
    r, c = lap.mean(1), lap.mean(0); rs = np.convolve(r, np.ones(9) / 9, 'same'); cs = np.convolve(c, np.ones(9) / 9, 'same')
    tr, tc = .3 * np.percentile(rs, 95), .3 * np.percentile(cs, 95)
    ys, xs = np.where(rs > tr)[0], np.where(cs > tc)[0]
    if len(ys) and len(xs):
        bx = (xs[0], ys[0], xs[-1] + 1, ys[-1] + 1)
        if (bx[2] - bx[0]) * (bx[3] - bx[1]) < .85 * im.size[0] * im.size[1]: im = im.crop(bx)
    return im
def trim(im): return content(im)
def crop_to(im, ar, fx=None):
    W, H = im.size
    if W / H > ar:  # too wide
        nw = round(H * ar); cx = (fx if fx is not None else .5) * W
        x = int(min(max(0, cx - nw / 2), W - nw)); return im.crop((x, 0, x + nw, H))
    nh = round(W / ar); return im.crop((0, 0, W, nh))   # keep the top (heads)
rep = dict(new=0, added=0, kept=0, nofaces=[])
os.makedirs(out + '/p', exist_ok=True); os.makedirs(out + '/b', exist_ok=True); os.makedirs(out + '/ic', exist_ok=True)
done = {}
for (oid, k), r in sorted(best.items()):
    old = oid in has or oid in haveIc
    if not os.environ.get('REPLACE') and ((k == 'i' and oid in haveIc) or (k in 'pb' and k in has.get(oid, ''))): rep['kept'] += 1; continue
    im = trim(Image.open(r['path']).convert('RGB'))
    if k != 'i' and im.size[0] / im.size[1] < .6:   # panel squeezed sideways when the sheet was cut: give it back its width
        im = im.resize((round(im.size[1] * 2 / 3), im.size[1]), Image.LANCZOS)
    if k != 'i' and .6 <= im.size[0] / im.size[1] < .75:
        # some packs squeezed square panels into 2:3; if the face reads better 1.5x wider, use that
        wide = im.resize((round(im.size[0] * 1.5), im.size[1]), Image.LANCZOS)
        f0, f1 = face_x(im), face_x(wide)
        force = os.environ.get('WIDE_PACKS') and re.search(os.environ['WIDE_PACKS'], r['path'])
        if force or (f1 and (not f0 or f1[3] > f0[3] + .15)): im = wide; rep.setdefault('unsqueezed', []).append(oid + k)
    need = (90, 90) if k == 'i' else (260, 330)
    if im.size[0] < need[0] or im.size[1] < need[1] * (.8 if im.size[0] > im.size[1] else 1): rep.setdefault('small', []).append(f'{oid}{k} {im.size}'); continue
    if k == 'i':
        fx = face_x(im) if abs(im.size[0] / im.size[1] - 1) > .05 else None
        im = crop_to(im, 1, fx[0] if fx else None).resize((112, 112), Image.LANCZOS); im.save(f'{out}/ic/{oid}.webp', quality=82)
    else:
        fx = None
        if im.size[0] / im.size[1] > .72:
            f = face_x(im); fx = f[0] if f else None
            if f is None: rep['nofaces'].append(f'{oid}{k}')
        else:
            f = face_x(im)
            if k == 'p' and f and f[2] < .16:   # small head in a full-figure picture: zoom in on the upper body
                W, H = im.size; w = W * min(1, max(.62, f[2] / .2)); h = w * 1.5
                x = min(max(0, f[0] * W - w / 2), W - w); y = min(max(0, min(f[1] * H - .3 * h, f[4] * H - .08 * h)), H - h)
                im = im.crop((int(x), int(y), int(x + w), int(y + h)))
            elif k == 'p' and not f:   # no face found (profile, looking up): these are full figures with the head high, so take the upper middle
                W, H = im.size; w = W * .72; im = im.crop((int((W - w) / 2), 0, int((W + w) / 2), int(min(H, w * 1.5))))
        im = crop_to(im, 2 / 3, fx).resize((400, 600), Image.LANCZOS); im.save(f'{out}/{k}/{oid}.webp', quality=80)
    done.setdefault(oid, set()).add(k); rep['added' if old else 'new'] += 1
json.dump({o: ''.join(sorted(v)) for o, v in done.items()}, open(out + '/done.json', 'w'))
print(rep, len(done), 'officers'); print('BAD', bad)
