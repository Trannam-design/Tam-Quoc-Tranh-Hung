# remove bright separator lines near the edges of 400x600 art (art/p, art/b), then refit to 400x600
import sys, os, numpy as np
from PIL import Image
def band(prof, lim, inner):
    n = 0
    for i in range(lim):
        if prof[i] > 185 and prof[i] > inner + 40: n = i + 1
    return n + (2 if n else 0)
def fix(path):
    im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(int).min(2); H, W = a.shape
    r, c = a.mean(1), a.mean(0)
    t = band(r, 45, np.median(r[45:90])); b = band(r[::-1], 45, np.median(r[::-1][45:90]))
    l = band(c, 40, np.median(c[40:80])); rr = band(c[::-1], 40, np.median(c[::-1][40:80]))
    if not (t or b or l or rr): return False
    im = im.crop((l, t, W - rr, H - b)); w, h = im.size
    if w / h > 2 / 3: nw = round(h * 2 / 3); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
    else: im = im.crop((0, 0, w, round(w * 1.5)))
    im.resize((400, 600), Image.LANCZOS).save(path, quality=80); return True
n = 0
for d in sys.argv[1:]:
    for f in sorted(os.listdir(d)):
        if f.endswith('.webp') and fix(os.path.join(d, f)): n += 1; print(d[-2:], f[:5], end='; ')
print('\nfixed', n)
