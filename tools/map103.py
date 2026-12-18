# v1.03 (Nam 2026-12-18 04:37): even out the map (crowded centre spread out), zigzag borders like a province map.
# 1) relax city positions (min distance DMIN map units, weak pull home, stay on land);
# 2) warp road paths with the city moves (inverse-distance field: ends follow their cities exactly);
# 3) territory = nearest city on domain-warped coordinates (3 noise octaves) inside the old land mask, one piece per city,
#    traced pixel-exact and lightly simplified so borders zigzag; edges (a, b) from a's outline where b is next door.
# Usage: python3 -I map103.py in.html out.json [DMIN] [K] [seed]
import sys, re, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from skimage import measure
from skimage.measure import approximate_polygon
s = open(sys.argv[1], encoding='utf8').read()
DMIN = float(sys.argv[3]) if len(sys.argv) > 3 else 30; K = float(sys.argv[4]) if len(sys.argv) > 4 else .015
SEED = int(sys.argv[5]) if len(sys.argv) > 5 else 7
kd = 'window.__TQ_DATA__='; i = s.index(kd) + len(kd); D, _ = json.JSONDecoder().raw_decode(s[i:])
C = D['cities']['cities']; keys = [c['key'] for c in C]; idx = {k: n for n, k in enumerate(keys)}
line = [l for l in s.split('\n') if l.startswith('const GEO = ')][0]
G = json.loads(line[len('const GEO = '):].rstrip().rstrip(';'))
rline = [l for l in s.split('\n') if l.startswith('const ROAD_D = ')][0]
RD = json.loads(rline[len('const ROAD_D = '):].rstrip().rstrip(';'))
Wm, Hm = 1200, 800
m = Image.new('L', (Wm, Hm), 0); dr = ImageDraw.Draw(m)
for d in G['r'].values():
    for sub in re.findall(r'M[^M]+', d):
        p = [(float(a), float(b)) for a, b in re.findall(r'([-\d.]+) ([-\d.]+)', sub)]
        if len(p) > 2: dr.polygon(p, fill=255)
land = ndimage.binary_closing(np.array(m) > 0, iterations=4)
lab_, n_ = ndimage.label(land); sz = ndimage.sum(land, lab_, range(1, n_ + 1)); land = lab_ == (np.argmax(sz) + 1)
dist = ndimage.distance_transform_edt(land); gy, gx = np.gradient(dist)
# 1) positions
P0 = np.array([c['pos'] for c in C], float); P = P0.copy()
for it in range(600):
    F = np.zeros_like(P)
    for a in range(len(P)):
        for b in range(a + 1, len(P)):
            v = P[a] - P[b]; dd = np.hypot(*v)
            if dd < DMIN: f = (DMIN - dd) / 2 * .35 * v / max(dd, .1); F[a] += f; F[b] -= f
    P += F + K * (P0 - P)
    for a in range(len(P)):
        x, y = P[a] * 4 + 20; xi, yi = int(np.clip(x, 0, Wm - 1)), int(np.clip(y, 0, Hm - 1))
        if dist[yi, xi] < 22: P[a] += np.array([gx[yi, xi], gy[yi, xi]]) * 1.5
P = np.round(P, 1)
px0 = P0 * 4 + 20; px1 = P * 4 + 20; dv = px1 - px0
def warp(x, y):
    d2 = (px0[:, 0] - x) ** 2 + (px0[:, 1] - y) ** 2
    j = int(np.argmin(d2))
    if d2[j] < 1e-6: return x + dv[j, 0], y + dv[j, 1]
    w = 1 / d2 ** 1.5; w /= w.sum()
    return x + float(w @ dv[:, 0]), y + float(w @ dv[:, 1])
num = re.compile(r'(-?\d+(?:\.\d+)?)[ ,](-?\d+(?:\.\d+)?)')
RD2 = {k: num.sub(lambda mm: '%.1f %.1f' % warp(float(mm.group(1)), float(mm.group(2))), v) for k, v in RD.items()}
# 2) territory
rng = np.random.default_rng(SEED)
def vnoise(scale):
    gh, gw = Hm // scale + 3, Wm // scale + 3
    g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8)).resize((gw * scale, gh * scale), Image.BILINEAR if scale < 30 else Image.BICUBIC)
    return (np.asarray(g, np.float32)[:Hm, :Wm] / 255 - .5) * 2
OCT = [(170, 20), (55, 10), (22, 6), (9, 4)]
wx = sum(a * vnoise(sc) for sc, a in OCT); wy = sum(a * vnoise(sc) for sc, a in OCT)
yy, xx = np.mgrid[:Hm, :Wm].astype(np.float32); qx, qy = xx + wx, yy + wy
best = np.full((Hm, Wm), np.inf, np.float32); lab = np.full((Hm, Wm), -1, np.int32)
for n, (x, y) in enumerate(px1):
    d2 = (qx - x) ** 2 + (qy - y) ** 2; u = d2 < best; best[u] = d2[u]; lab[u] = n
lab[~land] = -1
for _ in range(3):  # one piece per city: stray bits join the neighbour around them
    for n, (x, y) in enumerate(px1):
        cc, k = ndimage.label(lab == n)
        if k <= 1: continue
        home = cc[int(round(y)), int(round(x))]
        for j in range(1, k + 1):
            if j == home: continue
            part = cc == j; ring = ndimage.binary_dilation(part, iterations=1) & ~part & (lab >= 0) & (lab != n)
            if ring.any(): lab[part] = np.bincount(lab[ring]).argmax()
TOL = 2.4
def fmtp(p, close): return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + ('Z' if close else '')
L2 = np.pad(lab, 1, constant_values=-1)
R = {}; E = {}
for n, k in enumerate(keys):
    M = np.pad((lab == n).astype(np.float32), 1)
    parts = []
    for c in measure.find_contours(M, .5):
        if len(c) < 8: continue
        # neighbour label at each outline point: the cell just outside
        nb = []
        for r, q in c:
            r0, r1, q0, q1 = int(math.floor(r)), int(math.ceil(r)), int(math.floor(q)), int(math.ceil(q))
            cand = [L2[a, b] for a in (r0, r1) for b in (q0, q1)]
            o = [v for v in cand if v != n]
            nb.append(o[0] if o else -1)
        nb = np.array(nb)
        xy = np.stack([c[:, 1] - 1, c[:, 0] - 1], 1)
        parts.append(fmtp(approximate_polygon(xy, TOL), True))
        Lc = len(nb); st = next((t for t in range(Lc) if nb[t] != nb[t - 1]), None)
        runs = [(nb[0], list(range(Lc)))] if st is None else []
        if st is not None:
            cur, lb = [st], nb[st]
            for step in range(1, Lc + 1):
                j = (st + step) % Lc
                if nb[j] == lb and step < Lc: cur.append(j)
                else: cur.append(j); runs.append((lb, cur)); cur, lb = [j], nb[j]
        for lb, ix in runs:
            if lb < 0 or lb < n or len(ix) < 3: continue
            E.setdefault((k, keys[lb]), []).append(fmtp(approximate_polygon(xy[ix], TOL), False))
    R[k] = ''.join(parts)
edges = [[a, b, ''.join(v)] for (a, b), v in E.items()]
out = {'pos': {k: [float(x), float(y)] for k, (x, y) in zip(keys, P)}, 'road': RD2, 'geo': {'r': R, 'e': edges, 'f': G['f']}}
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':'), ensure_ascii=False)
# preview
im = Image.open(sys.argv[6]).resize((Wm, Hm)).convert('RGB') if len(sys.argv) > 6 else Image.new('RGB', (Wm, Hm), (230, 215, 180))
pal = (rng.random((len(keys), 3)) * 160 + 60).astype(np.uint8)
ov = np.asarray(im).copy(); msk = lab >= 0; ov[msk] = (ov[msk] * .5 + pal[lab[msk]] * .5).astype(np.uint8)
bd = msk & ((np.roll(lab, 1, 0) != lab) | (np.roll(lab, 1, 1) != lab)); ov[bd] = (40, 20, 10)
im = Image.fromarray(ov); d2 = ImageDraw.Draw(im)
for k2, v in RD2.items():
    pts = [tuple(map(float, t)) for t in num.findall(v)]; d2.line(pts, fill=(250, 235, 180), width=2)
for n, (x, y) in enumerate(px1): d2.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(0, 0, 0)); d2.text((x + 6, y - 6), C[n]['name']['vi'], fill=(0, 0, 0))
im.save(sys.argv[2].replace('.json', '.png'))
print('ok', len(R), 'edges', len(edges), 'moved max', round(float(np.hypot(*(P - P0).T).max()), 1))
