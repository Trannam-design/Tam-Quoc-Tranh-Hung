# Nam Goi01 (5 officers) -> art/p, art/b 400x600 webp + 112 icon; trims light separator edges
import sys, glob, os, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
def trim(im):
    a = np.asarray(im).astype(int); lo = a.min(2)
    H, W = lo.shape
    def cut(prof, lim):
        # innermost separator line (bright spike) within the outer band
        med = np.median(prof[:lim * 2]); n = 0
        for i in range(lim):
            if prof[i] > 150 and prof[i] > med + 45: n = i + 1
        return n + (3 if n else 0)
    t = cut(lo.mean(1), H // 7); b = cut(lo.mean(1)[::-1], H // 7)
    l = cut(lo.mean(0), W // 7); r = cut(lo.mean(0)[::-1], W // 7)
    return im.crop((l, t, W - r, H - b)), (t, b, l, r)
def fit(im, w, h):
    W, H = im.size; s = max(w / W, h / H)
    im = im.resize((round(W * s), round(H * s)), Image.LANCZOS)
    W, H = im.size; x = (W - w) // 2; y = 0 if H > h else 0
    return im.crop((x, y, x + w, y + h))
os.makedirs(out + '/p', exist_ok=True); os.makedirs(out + '/b', exist_ok=True); os.makedirs(out + '/ic', exist_ok=True)
for f in sorted(glob.glob(src + '/O*_*.png')):
    oid, _, kind = os.path.basename(f)[:-4].split('_')
    im, cuts = trim(Image.open(f).convert('RGB'))
    if kind == 'icon': fit(im, 112, 112).save(f'{out}/ic/{oid}.webp', quality=82)
    else: fit(im, 400, 600).save(f'{out}/{"p" if kind=="portrait" else "b"}/{oid}.webp', quality=82)
    print(oid, kind, cuts)
