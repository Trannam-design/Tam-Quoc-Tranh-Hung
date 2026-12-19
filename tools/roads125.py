# v1.25 (Nam 2026-12-19 20:39): roads were bunching up (parallel roads squeezed together along province lines).
# Redraw every road as one smooth, gently bent curve between its two cities: pick the bend that keeps away from
# other cities, from other roads and from the sea; no terrain following ("không cần quá giống thực tế").
# Usage: python3 -I roads125.py in.html out.json [preview.png]
import sys, re, json, math, io, base64
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
s = open(sys.argv[1], encoding='utf8').read()
kd = 'window.__TQ_DATA__='; i = s.index(kd) + len(kd); D, _ = json.JSONDecoder().raw_decode(s[i:])
C = D['cities']['cities']; pos = {c['key']: np.array(c['pos'], float) * 4 + 20 for c in C}
ROADS = D['cities']['roads']
Wm, Hm = 1200, 800
m = re.search(r'window\.__RELIEF\s*=\s*["\']data:image/jpeg;base64,([A-Za-z0-9+/=]+)', s)
rel = np.asarray(Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGB').resize((Wm, Hm), Image.BILINEAR)).astype(int)
r, g, b = rel[..., 0], rel[..., 1], rel[..., 2]
sea = (b > r + 8) & (g > r + 4) & (r < 120)
sea = ndimage.binary_opening(sea, iterations=2)
lab_, n_ = ndimage.label(sea); sz = ndimage.sum(sea, lab_, range(1, n_ + 1))
sea = np.isin(lab_, [k + 1 for k, v in enumerate(sz) if v > 3000])
def curve(a, b, k, k2=0.0, n=40):
    A, B = pos[a], pos[b]; d = B - A; L = np.hypot(*d); nrm = np.array([-d[1], d[0]]) / L
    t = np.linspace(0, 1, n)[:, None]
    # cubic with both handles bent: k = overall bend, k2 = S-shape
    c1 = A + d / 3 + nrm * L * (k + k2); c2 = A + 2 * d / 3 + nrm * L * (k - k2)
    pts = (1 - t) ** 3 * A + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * B
    return pts, (c1, c2)
def seg_dist(P, Q):
    # min distance from points P to polyline Q
    out = np.full(len(P), 1e9)
    for j in range(len(Q) - 1):
        a, b = Q[j], Q[j + 1]; ab = b - a; l2 = ab @ ab + 1e-9
        t = np.clip(((P - a) @ ab) / l2, 0, 1); proj = a + t[:, None] * ab
        out = np.minimum(out, np.hypot(*(P - proj).T))
    return out
done = {}
order = sorted(ROADS, key=lambda e: np.hypot(*(pos[e[0]] - pos[e[1]])))
KS = [.035, -.035, .07, -.07, .11, -.11, .16, -.16]
K2 = [0, .05, -.05]
for a, b in order:
    best = None
    for k in KS:
        for k2 in K2:
            pts, cp = curve(a, b, k, k2)
            mid = pts[3:-3]
            pen = 0
            for c, p in pos.items():
                if c in (a, b): continue
                dd = np.hypot(*(mid - p).T).min()
                if dd < 40: pen += (40 - dd) * 30
            for (x, y), q in done.items():
                share = {x, y} & {a, b}
                P = mid if not share else pts[8:-8]
                if len(P) == 0: continue
                dd = seg_dist(P, q)
                close = dd < 16
                pen += close.sum() * 40 + (dd < 24).sum() * 4
            ix = np.clip(pts[:, 0].astype(int), 0, Wm - 1); iy = np.clip(pts[:, 1].astype(int), 0, Hm - 1)
            pen += sea[iy, ix].sum() * 40
            pen += abs(k) * 900 + abs(k2) * 2500
            if best is None or pen < best[0]: best = (pen, k, k2, pts, cp)
    done[(a, b)] = best[3]
    best_cp = best[4]
    A, B = pos[a], pos[b]
    done[(a, b)] = best[3]
    if best[0] > 300: print('busy', a, b, round(best[0]), best[1], best[2])
    globals().setdefault('OUT', {})[f'{a}|{b}'] = f'M{A[0]:.1f} {A[1]:.1f}C{best_cp[0][0]:.1f} {best_cp[0][1]:.1f} {best_cp[1][0]:.1f} {best_cp[1][1]:.1f} {B[0]:.1f} {B[1]:.1f}'
json.dump(OUT, open(sys.argv[2], 'w'))
if len(sys.argv) > 3:
    im = Image.fromarray(rel.astype(np.uint8)); dr = ImageDraw.Draw(im)
    for q in done.values(): dr.line([tuple(p) for p in q], fill=(255, 220, 120), width=4)
    for c, p in pos.items(): dr.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=(160, 20, 20))
    im.save(sys.argv[3])
print(len(OUT), 'roads')
