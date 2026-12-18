# v1.02: smoother territory borders. Rasterise the current city areas (GEO.r) at 3x, blur each city's mask (interior
# borders strongly, the coast lightly), take the winner per pixel and trace sub-pixel contours, so neighbouring areas
# share one smooth curve and the stair-steps of the old raster tracing go away. Edges (a, b) are the stretches of a's
# outline where b is the runner-up. Frontier (GEO.f) is smoothed with Chaikin. Usage: python3 -I geo102.py in.html out.json
import sys, re, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from skimage import measure
s = open(sys.argv[1], encoding='utf8').read()
line = [l for l in s.split('\n') if l.startswith('const GEO = ')][0]
G = json.loads(line[len('const GEO = '):].rstrip().rstrip(';'))
keys = list(G['r'].keys()); K = len(keys)
S = 3; Wd, Ht = 1200 * S, 800 * S
lab = Image.new('I', (Wd, Ht), 0); dr = ImageDraw.Draw(lab)
def pts_of(d): return [[(float(a), float(b)) for a, b in re.findall(r'([-\d.]+) ([-\d.]+)', sub)] for sub in re.findall(r'M[^M]+', d)]
for n, k in enumerate(keys, 1):
    for p in pts_of(G['r'][k]):
        if len(p) > 2: dr.polygon([(x * S, y * S) for x, y in p], fill=n)
lab = np.array(lab)
land = lab > 0
# close tiny gaps between neighbours (old tracing left hairlines)
land = ndimage.binary_closing(land, iterations=3)
# fill land pixels with label 0 by nearest label
idx = ndimage.distance_transform_edt(lab == 0, return_distances=False, return_indices=True)
labf = lab[idx[0], idx[1]]
SIG_IN, SIG_COAST = float(sys.argv[3]) if len(sys.argv) > 3 else 9.0 * S / 3 * 1.0, 2.2 * S / 3
SIG_IN = SIG_IN * S
Lsm = ndimage.gaussian_filter(land.astype(np.float32), SIG_COAST)
B = np.stack([ndimage.gaussian_filter((labf == n).astype(np.float32), SIG_IN) for n in range(1, K + 1)])
order = np.argsort(-B, axis=0); top = order[0]; sec = order[1]
Btop = np.take_along_axis(B, order[:1], 0)[0]; Bsec = np.take_along_axis(B, order[1:2], 0)[0]
def chaikin(p, it=2, closed=True):
    p = np.asarray(p)
    for _ in range(it):
        q = np.roll(p, -1, 0) if closed else p[1:]
        a = p if closed else p[:-1]
        r = np.empty((len(a) * 2, 2)); r[0::2] = .75 * a + .25 * q; r[1::2] = .25 * a + .75 * q
        p = r if closed else np.vstack([p[:1], r, p[-1:]])
    return p
def simplify(p, tol):
    from skimage.measure import approximate_polygon
    return approximate_polygon(np.asarray(p), tol)
def fmtp(p, close):
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + ('Z' if close else '')
R = {}; E = {}
for n, k in enumerate(keys):
    Bn = B[n]; others = np.where(top == n, Bsec, Btop)
    F = np.minimum((Bn - others) * 40, (Lsm - .5) * 4)   # >0 inside city n and on land
    F = np.pad(F, 1, constant_values=-1)
    cs = measure.find_contours(F, 0)
    paths = []; 
    for c in cs:
        c = c - 1
        if len(c) < 12: continue
        area = .5 * abs(np.dot(c[:, 1], np.roll(c[:, 0], 1)) - np.dot(c[:, 0], np.roll(c[:, 1], 1)))
        if area < (6 * S) ** 2: continue
        xy = np.stack([c[:, 1], c[:, 0]], 1) / S
        # edge runs: runner-up label along the outline (only where it is not coast)
        yy = np.clip(np.round(c[:, 0]).astype(int), 0, Ht - 1); xx = np.clip(np.round(c[:, 1]).astype(int), 0, Wd - 1)
        comp = []
        for y, x in zip(yy, xx):
            if Lsm[y, x] < .62 and abs(Bn[y, x] - (Bsec[y, x] if top[y, x] == n else Btop[y, x])) > .02: comp.append(-1); continue
            col = B[:, y, x].copy(); col[n] = -1; comp.append(int(col.argmax()))
        comp = np.array(comp)
        # majority smoothing of the run labels
        comp2 = comp.copy()
        for i in range(len(comp)):
            w = comp[max(0, i - 4): i + 5]; v, cnt = np.unique(w, return_counts=True); comp2[i] = v[cnt.argmax()]
        comp = comp2
        sp = simplify(xy, .25); paths.append(fmtp(sp, True))
        # split into runs (cyclic)
        L = len(comp); start = next((i for i in range(L) if comp[i] != comp[i - 1]), None)
        if start is None: runs = [(comp[0], list(range(L)) + [0])]
        else:
            runs = []; i = start
            cur = [i]; lbl = comp[i]
            for step in range(1, L + 1):
                j = (start + step) % L
                if comp[j] == lbl and step < L: cur.append(j)
                else: cur.append(j); runs.append((lbl, cur)); cur = [j]; lbl = comp[j]
        for lbl, ix in runs:
            if lbl < 0 or len(ix) < 3: continue
            m = keys[lbl]
            if keys.index(m) < n: continue  # one copy per pair (other side draws it)
            pe = simplify(xy[ix], .25)
            E.setdefault((k, m), []).append(fmtp(pe, False))
    R[k] = ''.join(paths)
edges = [[a, b, ''.join(v)] for (a, b), v in E.items()]
# frontier
fr = []
for p in pts_of(G['f']):
    if len(p) > 3:
        cl = np.hypot(p[0][0] - p[-1][0], p[0][1] - p[-1][1]) < 2
        fr.append(fmtp(simplify(chaikin(simplify(np.array(p), .8), 3, cl), .2), cl))
out = {'r': R, 'e': edges, 'f': ''.join(fr)}
txt = json.dumps(out, separators=(',', ':'), ensure_ascii=False)
open(sys.argv[2], 'w', encoding='utf8').write(txt)
print('ok cities', len(R), 'edges', len(edges), 'old edges', len(G['e']), 'bytes', len(txt), 'old', len(line))
