# v1.31: some duel-pack battle pictures end in a blurred mirror image of themselves; find the mirror line and cut it off
import numpy as np, sys
from PIL import Image, ImageFilter
kind = sys.argv[1]
for k in sys.argv[2:]:
    p = f'art/{kind}/{k}.webp'; im = Image.open(p).convert('RGB')
    a = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(3))).astype(float); H = a.shape[0]
    best = None
    for r in range(int(H * .5), H - 30):
        n = min(60, H - r - 1); dd = np.abs(a[r + 1:r + 1 + n] - a[r - n:r][::-1]).mean()
        if best is None or dd < best[0]: best = (dd, r)
    dd, r = best; print(k, r, round(dd, 1))
    if dd > 12: continue
    im = im.crop((0, 0, im.width, r)); h = im.height; w = round(h * 2 / 3); x = (im.width - w) // 2
    im.crop((x, 0, x + w, h)).resize((400, 600), Image.LANCZOS).save(p, quality=82)
# top mirror (portraits of the same pack carry an upside-down copy of the head above): kind 'pt'
# applied once by hand for p/O0397 O0486 O0496 O0693: mirror line at y=120 → crop (0,121,400,600), centre 2:3, 400x600
