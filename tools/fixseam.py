# cut off strips of a neighbouring picture (sharp seam within 16% of an edge) from art/p, art/b; refit 400x600
import sys, os, numpy as np
from PIL import Image
def seams(a):
    H, W = a.shape[:2]; g = a.mean(2); cut = dict(t=0, b=0, l=0, r=0)
    for axis, n in ((0, H), (1, W)):
        d = np.abs(np.diff(g, axis=axis)).mean(1 - axis); lim = int(n * .16); md = np.median(d)
        for i in list(range(2, lim)) + list(range(n - lim, n - 3)):
            if d[i] > 5 * md and d[i] > 22 and d[i] == d[max(0, i - 5):i + 6].max():
                if axis == 0:
                    if i < n / 2: cut['t'] = max(cut['t'], i + 3)
                    else: cut['b'] = max(cut['b'], n - i + 2)
                else:
                    if i < n / 2: cut['l'] = max(cut['l'], i + 3)
                    else: cut['r'] = max(cut['r'], n - i + 2)
    return cut
def fix(path):
    im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(np.float32); H, W = a.shape[:2]
    c = seams(a)
    if not any(c.values()): return None
    im = im.crop((c['l'], c['t'], W - c['r'], H - c['b'])); w, h = im.size
    if w / h > 2 / 3: nw = round(h * 2 / 3); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
    else: nh = round(w * 1.5); y = 0 if c['b'] else h - nh; im = im.crop((0, y, w, y + nh))
    im.resize((400, 600), Image.LANCZOS).save(path, quality=80); return c
if __name__ == '__main__':
    for d in sys.argv[1:]:
        for f in sorted(os.listdir(d)):
            r = fix(os.path.join(d, f))
            if r: print(d[-1] + '/' + f[:5], r)
