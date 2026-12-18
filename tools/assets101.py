# v1.01 assets from Nam's sheets (cut by cut4.py): Chinese glyphs inpainted, baked date/scenario text erased for live text.
# Usage: python3 -I assets101.py /tmp/ui3 out.json
import sys, os, io, base64, json
import numpy as np
from PIL import Image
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
GLYPH = {'r_food': [(50, 68, 112, 122)], 'q_kinh': [(126, 80, 184, 126)], 'q_luong': [(120, 140, 158, 178)],
         'q_hoc': [(56, 40, 100, 112)], 'k_tuyenquan': [(44, 22, 88, 80)]}
WIDTH = {'k_': 260, 'q_go_': 300, 'q_go': 560, 'q_': 112, 'd_': 400, 'c_title': 580, 'c_scen': 600, 'r_': 72, 's_': 116, 'f_': 330}
R = {}
for f in sorted(os.listdir(src)):
    k = f[:-4]; im = Image.open(os.path.join(src, f)).convert('RGBA')
    if k in GLYPH: im = erase(im, GLYPH[k])
    if k == 'f_date': im = erase(im, [(82, 24, 208, 53), (57, 61, 230, 85)], thr=70)
    w = next(v for p, v in sorted(WIDTH.items(), key=lambda kv: -len(kv[0])) if k.startswith(p))
    if im.width > w: im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
    R[k] = durl(im)
    if k == 'c_scen':
        b = erase(Image.open(os.path.join(src, f)).convert('RGBA'), [(140, 12, 472, 58)], thr=70)
        R['c_scen0'] = durl(b.resize((w, round(w * b.height / b.width)), Image.LANCZOS) if b.width > w else b)
json.dump(R, open(OUT, 'w')); print(len(R), sum(map(len, R.values())) // 1024, 'KB')
