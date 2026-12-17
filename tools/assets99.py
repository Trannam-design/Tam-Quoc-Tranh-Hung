# Build data URLs for v0.99: recropped officer icons, UI pack pieces, glyph-free campaign art.
import json, base64, io, re, sys
import numpy as np
from PIL import Image, ImageFilter
HTML = sys.argv[1]; OUT = sys.argv[2]
s = open(HTML, encoding='utf8').read()
def durl(im, q=84, lossless=False):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, lossless=lossless); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def load(u): return Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1])))
def erase(im, boxes, thr=60):
    # glyph pixels (far from the cloth's median colour) are filled by diffusion from their neighbours
    A = np.asarray(im.convert('RGB')).astype(np.float32).copy()
    M = np.zeros(A.shape[:2], bool)
    for x1, y1, x2, y2 in boxes:
        r = A[y1:y2, x1:x2]; bg = np.median(r.reshape(-1, 3), axis=0)
        m = np.abs(r - bg).sum(2) > thr
        for _ in range(2):
            mm = np.pad(m, 1); m = mm[1:-1,1:-1]|mm[:-2,1:-1]|mm[2:,1:-1]|mm[1:-1,:-2]|mm[1:-1,2:]
        M[y1:y2, x1:x2] |= m
    A[M] = np.nan
    for _ in range(400):
        P = np.pad(A, ((1, 1), (1, 1), (0, 0)), mode='edge')
        nb = np.stack([P[:-2,1:-1], P[2:,1:-1], P[1:-1,:-2], P[1:-1,2:]])
        mean = np.nanmean(nb, axis=0)
        fill = M & ~np.isnan(mean[..., 0])
        A[fill] = mean[fill]
        if not np.isnan(A).any(): break
    for _ in range(25):  # smooth the filled area a little more
        P = np.pad(A, ((1, 1), (1, 1), (0, 0)), mode='edge')
        A[M] = ((P[:-2,1:-1] + P[2:,1:-1] + P[1:-1,:-2] + P[1:-1,2:]) / 4)[M]
    return Image.fromarray(np.nan_to_num(A).clip(0, 255).astype(np.uint8))
R = {}
# 1) officer icons centred on the face (crop boxes from recrop.json, made from art/p)
rc = json.load(open('/tmp/aud/recrop.json'))
R['ic'] = {}
for id, (l, t, S) in rc.items():
    im = Image.open(f'/home/user/repo/art/p/{id}.webp').convert('RGB').crop((l, t, l + S, t + S)).resize((112, 112), Image.LANCZOS)
    R['ic'][id] = durl(im, 80)
# 2) UI pack pieces
import os
R['uip'] = {}
for f in sorted(os.listdir('/tmp/aud/ui')):
    im = Image.open('/tmp/aud/ui/' + f)
    R['uip'][f[:-4]] = durl(im, 86) if im.mode != 'RGBA' else durl(im, 88)
# 3) campaign art: erase Chinese characters / emblems on flags
cards = json.loads(re.search(r'const CC_CARD = (\{.*?\});', s).group(1))
CB = {'S184': [(178, 48, 214, 82), (43, 76, 62, 97), (276, 56, 294, 72)],
      'S221': [(84, 54, 114, 82), (182, 44, 210, 72), (280, 68, 302, 94)],
      'S190': [(156, 56, 172, 74), (223, 36, 240, 52), (241, 46, 257, 62)],
      'S225': [(340, 44, 358, 62)], 'S228': [(335, 86, 352, 102)]}
R['card'] = {k: durl(erase(load(cards[k]), b), 88) for k, b in CB.items()}
i = s.find('Object.assign(CC_ART, {'); hdr = re.search(r"hdr: '(data:[^']+)'", s[i:]).group(1)
R['hdr'] = durl(erase(load(hdr), [(214, 60, 278, 120)], 50), 88)
json.dump(R, open(OUT, 'w'))
print({k: len(v) for k, v in R.items()})
