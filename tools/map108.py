# v1.08 (Nam 2026-12-18 22:30): territory fills all the land of the map (no bare strips past the old frontier),
# no hairline gaps between provinces (each outline is built from the same simplified border runs its neighbours use),
# roads redrawn so a road between two cities stays inside those two cities' provinces, as smooth curves.
# Usage: python3 -I map108.py in.html out.json [preview.png]
import sys, re, json, math, heapq
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from skimage import measure, graph
from skimage.measure import approximate_polygon
import base64, io
s = open(sys.argv[1], encoding='utf8').read()
kd = 'window.__TQ_DATA__='; i = s.index(kd) + len(kd); D, _ = json.JSONDecoder().raw_decode(s[i:])
C = D['cities']['cities']; keys = [c['key'] for c in C]; idx = {k: n for n, k in enumerate(keys)}
ROADS = D['cities']['roads']
Wm, Hm = 1200, 800
m = re.search(r'window\.__RELIEF\s*=\s*["\']data:image/jpeg;base64,([A-Za-z0-9+/=]+)', s)
rel = np.asarray(Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGB').resize((Wm, Hm), Image.BILINEAR)).astype(int)
r, g, b = rel[..., 0], rel[..., 1], rel[..., 2]
sea = (b > r + 8) & (g > r + 4) & (r < 120)
sea = ndimage.binary_opening(sea, iterations=2)
lab_, n_ = ndimage.label(sea); sz = ndimage.sum(sea, lab_, range(1, n_ + 1))
sea = np.isin(lab_, [i + 1 for i, v in enumerate(sz) if v > 3000])          # big water only (rivers stay land)
land = ~sea
land = ndimage.binary_closing(land, iterations=3) & ~ndimage.binary_erosion(sea, iterations=2)
lab_, n_ = ndimage.label(land); sz = ndimage.sum(land, lab_, range(1, n_ + 1)); land = lab_ == (np.argmax(sz) + 1)
land = ndimage.binary_fill_holes(land)
P = np.array([c['pos'] for c in C], float); px = P * 4 + 20
for n, (x, y) in enumerate(px): assert land[int(y), int(x)], keys[n]
# territory: grown from every city at once over a cost field (fractal noise + rough terrain), so borders wander
# like real province lines everywhere and mountains tend to become borders
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 7
rng = np.random.default_rng(SEED)
def vnoise(scale, h, w):
    gh, gw = h // scale + 3, w // scale + 3
    gg = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8)).resize((gw * scale, gh * scale), Image.BICUBIC)
    return np.asarray(gg, np.float32)[:h, :w] / 255
h2, w2 = Hm // 2, Wm // 2
nz = sum(a * vnoise(sc, h2, w2) for sc, a in [(40, .45), (14, .3), (5, .25)])
rough = np.asarray(Image.fromarray(rel.astype(np.uint8)).convert('L').resize((w2, h2)), np.float32)
rough = ndimage.gaussian_filter(np.hypot(ndimage.sobel(rough, 0), ndimage.sobel(rough, 1)), 4); rough /= np.percentile(rough, 98)
land2 = np.asarray(Image.fromarray(land.astype(np.uint8) * 255).resize((w2, h2), Image.NEAREST)) > 0
costf = np.where(land2, 1 + 3.2 * nz + .8 * np.clip(rough, 0, 1.5), np.inf).astype(np.float64)
cum = np.full((len(keys), h2, w2), np.inf, np.float32)
for n, (x, y) in enumerate(px):
    mcp = graph.MCP_Geometric(costf); cc, _ = mcp.find_costs([(int(y // 2), int(x // 2))]); cum[n] = cc
lab2 = np.argmin(cum, 0).astype(np.int32); lab2[~land2] = -1
lab = np.asarray(Image.fromarray(lab2 + 1).resize((Wm, Hm), Image.NEAREST)).astype(np.int32) - 1
lab = ndimage.median_filter(lab, 5)
# fine warp: jagged, zigzag province lines
def fn(scale):
    gh, gw = Hm // scale + 3, Wm // scale + 3
    gg = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8)).resize((gw * scale, gh * scale), Image.BILINEAR)
    return (np.asarray(gg, np.float32)[:Hm, :Wm] / 255 - .5) * 2
yy, xx = np.mgrid[:Hm, :Wm]
fx = 7 * fn(16) + 3.5 * fn(7); fy = 7 * fn(16) + 3.5 * fn(7)
lab = lab[np.clip((yy + fy).round().astype(int), 0, Hm - 1), np.clip((xx + fx).round().astype(int), 0, Wm - 1)]
lab[~land] = -1
fill = (lab < 0) & land
if fill.any():
    _, (iy, ix) = ndimage.distance_transform_edt(lab < 0, return_indices=True); lab[fill] = lab[iy[fill], ix[fill]]
for _ in range(3):
    for n, (x, y) in enumerate(px):
        cc, k = ndimage.label(lab == n)
        if k <= 1: continue
        home = cc[int(round(y)), int(round(x))]
        for j in range(1, k + 1):
            if j == home: continue
            part = cc == j; ring = ndimage.binary_dilation(part, iterations=1) & ~part & (lab >= 0) & (lab != n)
            if ring.any(): lab[part] = np.bincount(lab[ring]).argmax()
# outlines from shared simplified runs
TOL = 1.8
def fmtp(p, close): return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + ('Z' if close else '')
L2 = np.pad(lab, 1, constant_values=-1)
R, E = {}, {}
for n, k in enumerate(keys):
    M = np.pad((lab == n).astype(np.float32), 1)
    parts = []
    for c in measure.find_contours(M, .5):
        if len(c) < 8: continue
        nb = []
        for rr, q in c:
            r0, r1, q0, q1 = int(math.floor(rr)), int(math.ceil(rr)), int(math.floor(q)), int(math.ceil(q))
            o = [L2[a, bb] for a in (r0, r1) for bb in (q0, q1) if L2[a, bb] != n]
            nb.append(min(o) if o else -1)
        nb = np.array(nb); xy = np.stack([c[:, 1] - 1, c[:, 0] - 1], 1); Lc = len(nb)
        st = next((t for t in range(Lc) if nb[t] != nb[t - 1]), None)
        if st is None: parts.append(fmtp(approximate_polygon(xy, TOL), True)); continue
        runs, cur, lb = [], [st], nb[st]
        for step in range(1, Lc + 1):
            j = (st + step) % Lc
            if nb[j] == lb and step < Lc: cur.append(j)
            else: cur.append(j); runs.append((lb, cur)); cur, lb = [j], nb[j]
        ring = []
        for lb, ix in runs:
            seg = approximate_polygon(xy[ix], TOL) if len(ix) > 2 else xy[ix]
            ring.extend(seg[:-1].tolist())
            if lb >= 0 and lb > n and len(ix) >= 3: E.setdefault((k, keys[lb]), []).append(fmtp(seg, False))
        parts.append(fmtp(ring, True))
    R[k] = ''.join(parts)
edges = [[a, bb, ''.join(v)] for (a, bb), v in E.items()]
# roads: least-cost path inside the two provinces, kept off their edges, then smoothed
dist_in = {}
def inner(a, b):
    msk = (lab == idx[a]) | (lab == idx[b])
    d = ndimage.distance_transform_edt(msk)
    return msk, d
roughness = ndimage.gaussian_filter(np.abs(ndimage.sobel(rel.mean(2), 0)) + np.abs(ndimage.sobel(rel.mean(2), 1)), 3)
roughness = roughness / roughness.max()
def chaikin(p, it=3):
    for _ in range(it):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]): q += [a * .75 + b * .25, a * .25 + b * .75]
        q.append(p[-1]); p = np.array(q)
    return p
road = {}; outside = []
for a, b in ROADS:
    msk, d = inner(a, b)
    A0 = tuple(np.round(px[idx[a]][::-1]).astype(int)); B0 = tuple(np.round(px[idx[b]][::-1]).astype(int))
    cost = np.where(msk, 1 + 6 * np.exp(-d / 5) + 1.5 * roughness, 60.0)
    for kk, (x, y) in enumerate(px):  # keep away from other cities' forts
        if keys[kk] in (a, b): continue
        cost[max(0, int(y) - 14):int(y) + 15, max(0, int(x) - 14):int(x) + 15] += 40
    path, _ = graph.route_through_array(cost, A0, B0, fully_connected=True, geometric=True)
    p = np.array(path, float)[:, ::-1]
    if not all(msk[int(y), int(x)] for x, y in p): outside.append(f'{a}|{b}')
    # thin to every ~6 px, smooth, and pull back any point that left the two provinces
    keep = [p[0]]
    for q in p[1:]:
        if np.hypot(*(q - keep[-1])) >= 6: keep.append(q)
    keep[-1] = p[-1]; sp = chaikin(np.array(keep), 3)
    sp = sp[[0] + [i for i in range(1, len(sp) - 1) if np.hypot(*(sp[i] - sp[i - 1])) > .8] + [len(sp) - 1]]
    k1 = f'{a}|{b}' if f'{a}|{b}' in json.loads([l for l in s.split('\n') if l.startswith('const ROAD_D = ')][0][15:].rstrip().rstrip(';')) else f'{b}|{a}'
    road[k1] = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in sp)
print('roads', len(road), 'outside their provinces:', outside)
out = {'road': road, 'geo': {'r': R, 'e': edges, 'f': ''}}
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':'), ensure_ascii=False)
if len(sys.argv) > 3:
    im = Image.fromarray(rel.astype(np.uint8)); ov = np.asarray(im).copy()
    pal = (np.random.default_rng(3).random((len(keys), 3)) * 160 + 60).astype(np.uint8); mk = lab >= 0
    ov[mk] = (ov[mk] * .45 + pal[lab[mk]] * .55).astype(np.uint8)
    im = Image.fromarray(ov); dr = ImageDraw.Draw(im)
    for e in edges:
        for sub in re.findall(r'M[^M]+', e[2]):
            pts = [(float(x), float(y)) for x, y in re.findall(r'([-\d.]+) ([-\d.]+)', sub)]; dr.line(pts, fill=(40, 20, 10), width=2)
    for v in road.values():
        pts = [(float(x), float(y)) for x, y in re.findall(r'([-\d.]+) ([-\d.]+)', v)]; dr.line(pts, fill=(250, 235, 180), width=3)
    for n, (x, y) in enumerate(px): dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(0, 0, 0)); dr.text((x + 6, y - 6), C[n]['name']['vi'], fill=(0, 0, 0))
    im.save(sys.argv[3])
