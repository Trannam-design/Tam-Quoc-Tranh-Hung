# v1.00 assets: whole buttons from Nam's artboard (picture + baked text + frame), stat icons from Nam's 9-icon sheet
# (Chinese characters inpainted), Nam's new Tấn công banner. Usage: python3 -I assets100.py /tmp/ui2 out.json
import sys, os, io, base64, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1]; OUT = sys.argv[2]
def durl(im, q=86):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def erase(im, boxes, thr=60):
    A = np.asarray(im.convert('RGBA')).astype(np.float32).copy(); alpha = A[..., 3].copy(); A = A[..., :3]
    M = np.zeros(A.shape[:2], bool)
    for x1, y1, x2, y2 in boxes:
        r = A[y1:y2, x1:x2]; bg = np.median(r.reshape(-1, 3), axis=0)
        m = np.abs(r - bg).sum(2) > thr
        for _ in range(2):
            mm = np.pad(m, 1); m = mm[1:-1,1:-1]|mm[:-2,1:-1]|mm[2:,1:-1]|mm[1:-1,:-2]|mm[1:-1,2:]
        M[y1:y2, x1:x2] |= m
    A[M] = np.nan
    for _ in range(600):
        P = np.pad(A, ((1, 1), (1, 1), (0, 0)), mode='edge')
        with np.errstate(all='ignore'): mean = np.nanmean(np.stack([P[:-2,1:-1], P[2:,1:-1], P[1:-1,:-2], P[1:-1,2:]]), axis=0)
        fill = M & np.isnan(A[..., 0]) & ~np.isnan(mean[..., 0]); A[fill] = mean[fill]
        if not np.isnan(A).any(): break
    for _ in range(25):
        P = np.pad(A, ((1, 1), (1, 1), (0, 0)), mode='edge'); A[M] = ((P[:-2,1:-1] + P[2:,1:-1] + P[1:-1,:-2] + P[1:-1,2:]) / 4)[M]
    out = np.dstack([np.nan_to_num(A), alpha]).clip(0, 255).astype(np.uint8); return Image.fromarray(out, 'RGBA')
GLYPH = {'i_food': [(148, 212, 232, 288), (20, 198, 82, 278)], 'i_cityown': [(212, 68, 276, 126)], 'i_cityfoe': [(216, 72, 280, 132)]}
R = {}
for f in sorted(os.listdir(src)):
    k = f[:-4]; im = Image.open(os.path.join(src, f)).convert('RGBA')
    if k in GLYPH: im = erase(im, GLYPH[k])
    if k.startswith('i_'): im = im.resize((96, round(96 * im.height / im.width)), Image.LANCZOS)
    elif k == 'a_tancong': im = im.resize((560, round(560 * im.height / im.width)), Image.LANCZOS)
    elif k.startswith('a_') and im.width > 400: im = im.resize((400, round(400 * im.height / im.width)), Image.LANCZOS)
    R[k] = durl(im)
json.dump(R, open(OUT, 'w')); print(len(R), sum(map(len, R.values())) // 1024, 'KB')
